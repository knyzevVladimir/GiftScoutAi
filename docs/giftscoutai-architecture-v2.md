# GiftScoutAI Architecture v2.0
## Principal Engineer Review - Production-Ready Design

**Status**: ⚠️ ARCHITECTURE REVIEW COMPLETE - MAJOR IMPROVEMENTS REQUIRED  
**Reviewer**: Principal Software Architect  
**Review Date**: July 14, 2026  
**Previous Version**: 1.0 → **Current Version**: 2.0

---

## Executive Summary of Changes

This document represents a **major architectural revision** following a comprehensive Principal Engineer review. The previous design (v1.0) contained several critical flaws that would cause scalability, consistency, and maintenance issues in production.

### Critical Issues Identified:
1. ❌ **Domain Model Confusion**: Missing key entities (Models, Providers)
2. ❌ **Data Normalization Issues**: Provider-specific columns cause schema rigidity
3. ❌ **Source of Truth Violations**: Duplicate data stored in multiple tables
4. ❌ **Incorrect Time-Series Design**: Mixing snapshots with transactional data
5. ❌ **AI Table Anti-pattern**: Storing ephemeral cache data in PostgreSQL
6. ❌ **Over-engineered Repository Pattern**: Unnecessary abstraction for FastAPI
7. ❌ **Wrong Worker Technology**: APScheduler not suitable for production scale

### Major Improvements:
✅ **Proper Domain Model**: Clear separation of concerns  
✅ **Normalized Schema**: Provider prices in separate table  
✅ **Clear Data Ownership**: Single source of truth for all fields  
✅ **Immutable Event Log**: Proper time-series design  
✅ **Redis-only AI Cache**: No database pollution  
✅ **Clean FastAPI Pattern**: Direct SQLAlchemy, no repositories  
✅ **ARQ Worker Queue**: Production-grade async workers


---

## 1. Domain Model Analysis

### 1.1 Critical Review of v1.0 Domain Model

**❌ ISSUE**: The original design conflated several concepts:
- "Gift" represented both the NFT instance AND the model/template
- Provider-specific prices embedded in gift_prices table
- No distinction between marketplace and provider
- Missing the concept of "Gift Model" (e.g., all "Hellspawn" variants)

### 1.2 Corrected Domain Model ✅

**Core Entities** (in order of hierarchy):

```
Collection (e.g., "Lunar Snake")
    ↓
Gift Model (e.g., "Hellspawn" - specific model within collection)
    ↓
Gift Instance (e.g., "LunarSnake-140643" - specific numbered NFT)
    ↓
Attributes (MODEL, BACKDROP, SYMBOL)
```

**Market Entities**:

```
Provider (e.g., GetGems, MRKT, Portals, Tonnel)
    ↓
Price Snapshot (time-series: when, what, where, how much)
    ↓
Sale Event (immutable: transaction that occurred)
```

**User Entities**:

```
User
    ↓
Watchlist (many-to-many with Gift Instances)
    ↓
Alert (conditions on Gift Instances)
```

**Analytics Entities**:

```
Market Metrics (computed from Price Snapshots)
    ↓
Trading Signals (derived from Metrics)
```


### 1.3 Entity Definitions

#### Collection
- Represents a themed group of NFTs (e.g., "Lunar Snake", "Lol Pop")
- **Source of Truth**: Gift Asset API metadata
- **Immutable**: Name, theme
- **Mutable**: Stats (supply, holders, floor)

#### Gift Model
**⚠️ NEW ENTITY - Missing in v1.0**
- Represents a specific model/design within a collection
- Example: "Hellspawn", "Domino", "Harlequin" are all models in "Artisan Brick"
- **Why needed**: Multiple gift instances share the same model
- **Impact**: Enables model-level floor price tracking

#### Gift Instance (renamed from "Gift")
- Represents a single, numbered NFT
- Example: "LunarSnake-140643" (the 140,643rd Lunar Snake)
- **Unique identifier**: telegram_gift_id
- **Belongs to**: One Model, One Collection

#### Gift Attribute
- Represents customization on a gift instance
- Types: MODEL, BACKDROP, SYMBOL
- **Source**: Gift Asset API per instance

#### Provider
**⚠️ NEW ENTITY - Missing in v1.0**
- Marketplace where gifts are traded
- Examples: GetGems, MRKT, Portals, Tonnel
- **Why needed**: Normalize provider data, avoid column proliferation
- **Impact**: Adding new providers doesn't require schema changes

#### Price Snapshot
- **Immutable time-series record** of market state
- Captures: time, gift, provider, price
- **Source**: Gift Asset API price endpoints
- **Frequency**: Every 5 minutes per provider

#### Sale Event
- **Immutable record** of completed transaction
- Captures: time, gift, provider, price, buyer/seller (if available)
- **Source**: Gift Asset API sales history
- **Frequency**: Real-time as they occur


---

## 2. Database Design - Complete Redesign

### 2.1 Critical Analysis of v1.0 Schema

#### ❌ ISSUE 1: Provider Column Proliferation
**Problem in v1.0:**
```sql
CREATE TABLE gift_prices (
    price_getgems NUMERIC(20, 8),
    price_mrkt NUMERIC(20, 8),
    price_portals NUMERIC(20, 8),
    price_tonnel NUMERIC(20, 8),
    ...
);
```

**Why this is wrong:**
- Adding a new provider requires ALTER TABLE (schema migration)
- Sparse data (most gifts not on all providers)
- Cannot query "all providers" without listing columns
- Violates First Normal Form (1NF)

**Impact on Production:**
- Schema changes require downtime
- Wastes storage (NULLs everywhere)
- Makes analytics queries complex and brittle

#### ❌ ISSUE 2: Denormalized Current Prices
**Problem in v1.0:**
```sql
CREATE TABLE gifts (
    current_floor_price NUMERIC(20, 8),  -- ❌ DUPLICATE
    last_sale_price NUMERIC(20, 8),      -- ❌ DUPLICATE
    ...
);

CREATE TABLE collections (
    floor_price NUMERIC(20, 8),          -- ❌ DUPLICATE
    volume_24h NUMERIC(20, 8),           -- ❌ DUPLICATE
    ...
);
```

**Why this is wrong:**
- **Source of Truth Violation**: Same data in multiple tables
- **Consistency Risk**: Updates can fail partially
- **Stale Data**: current_floor_price becomes stale if not updated
- **Query Ambiguity**: Which is correct - gifts.current_floor_price or latest gift_prices?

**Impact on Production:**
- Data consistency bugs
- Complex update logic across multiple tables
- Debugging nightmare when prices don't match

#### ❌ ISSUE 3: Mixed Time-Series Design
**Problem in v1.0:**
```sql
CREATE TABLE gift_prices (
    time TIMESTAMPTZ NOT NULL,
    floor_price NUMERIC(20, 8),
    volume_24h NUMERIC(20, 8),          -- ❌ Aggregated metric in snapshot
    sales_count_24h INTEGER,            -- ❌ Computed value in snapshot
    model_floor NUMERIC(20, 8),         -- ❌ Collection-level in gift table
    collection_floor NUMERIC(20, 8)     -- ❌ Collection-level in gift table
);
```

**Why this is wrong:**
- Mixing raw snapshots with computed aggregates
- Collection-level data duplicated per gift
- volume_24h is a rolling window, not a point-in-time value
- Breaks TimescaleDB compression (computed fields change frequently)


### 2.2 Corrected Schema v2.0 ✅

#### 2.2.1 Collections Table (Simplified)
```sql
CREATE TABLE collections (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    short_name VARCHAR(50),
    description TEXT,
    
    -- Static metadata
    total_supply INTEGER NOT NULL,
    
    -- Telegram metadata
    telegram_collection_id BIGINT UNIQUE,
    
    -- Timestamps
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_collections_name ON collections(name);
```

**🔄 CHANGE**: Removed denormalized fields
- ❌ Removed: `floor_price`, `volume_24h`, `market_cap`, `health_index`, `unique_owners`
- ✅ Rationale: These are **computed from time-series data**, not source of truth
- ✅ Impact: Single source of truth (price_snapshots table)
- ✅ Query: Use views or application layer to compute current values

**Why This Is Better:**
- No stale data risk
- No dual updates
- Simpler worker logic
- Can recompute historical stats anytime

#### 2.2.2 Gift Models Table ⚠️ NEW
```sql
CREATE TABLE gift_models (
    id SERIAL PRIMARY KEY,
    collection_id INTEGER REFERENCES collections(id) ON DELETE CASCADE,
    
    model_name VARCHAR(100) NOT NULL,
    
    -- Metadata
    description TEXT,
    base_rarity_score NUMERIC(10, 2),
    
    -- Telegram metadata
    telegram_model_id BIGINT UNIQUE,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    
    UNIQUE(collection_id, model_name)
);

CREATE INDEX idx_models_collection ON gift_models(collection_id);
CREATE INDEX idx_models_name ON gift_models(model_name);
```

**🆕 NEW TABLE**: Gift Models
- ✅ Represents the template/design (e.g., "Hellspawn", "Domino")
- ✅ Multiple gift instances share same model
- ✅ Enables model-level price tracking
- ✅ Impact: Can track "Hellspawn floor price" across all instances

#### 2.2.3 Gift Instances Table (Simplified)
```sql
CREATE TABLE gift_instances (
    id SERIAL PRIMARY KEY,
    collection_id INTEGER REFERENCES collections(id) ON DELETE CASCADE,
    model_id INTEGER REFERENCES gift_models(id) ON DELETE SET NULL,
    
    -- Telegram identifiers
    telegram_gift_id BIGINT UNIQUE NOT NULL,
    telegram_gift_name VARCHAR(100) UNIQUE NOT NULL,
    telegram_gift_number INTEGER,
    telegram_nft_url TEXT,
    
    -- Media
    image_url TEXT,
    lottie_url TEXT,
    
    -- Rarity (computed, cached for performance)
    rarity_tier VARCHAR(50),
    rarity_score NUMERIC(10, 2),
    rarity_index NUMERIC(20, 10),
    
    -- Status flags
    is_hidden BOOLEAN DEFAULT FALSE,
    is_upgraded BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_gifts_collection ON gift_instances(collection_id);
CREATE INDEX idx_gifts_model ON gift_instances(model_id);
CREATE INDEX idx_gifts_telegram_id ON gift_instances(telegram_gift_id);
CREATE INDEX idx_gifts_name ON gift_instances(telegram_gift_name);
CREATE INDEX idx_gifts_rarity ON gift_instances(rarity_score DESC) WHERE is_hidden = FALSE;
```

**🔄 CHANGE**: Removed market data fields
- ❌ Removed: `current_floor_price`, `last_sale_price`, `last_sale_time`, `total_amount`
- ✅ Rationale: Market data belongs in time-series tables
- ✅ Impact: No stale price data, single source of truth
- ✅ Query: JOIN with price_snapshots or use views

**Why This Is Better:**
- Clear separation: gift metadata vs market data
- No consistency issues
- Rarity fields are **cached computed values** (acceptable for performance)


#### 2.2.4 Providers Table ⚠️ NEW
```sql
CREATE TABLE providers (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    display_name VARCHAR(100),
    website_url TEXT,
    fee_percentage NUMERIC(5, 2),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Seed data
INSERT INTO providers (name, display_name, fee_percentage) VALUES
    ('getgems', 'GetGems', 5.0),
    ('mrkt', 'MRKT', 5.0),
    ('portals', 'Portals', 5.0),
    ('tonnel', 'Tonnel', 5.0);
```

**🆕 NEW TABLE**: Providers
- ✅ Normalized provider metadata
- ✅ Adding new providers: INSERT row, no schema change
- ✅ Can store provider-specific settings (fees, API endpoints)
- ✅ Impact: Schema is extensible without migrations

#### 2.2.5 Price Snapshots Table (Redesigned)
```sql
CREATE TABLE price_snapshots (
    id BIGSERIAL,
    time TIMESTAMPTZ NOT NULL,
    
    gift_instance_id INTEGER NOT NULL REFERENCES gift_instances(id) ON DELETE CASCADE,
    provider_id INTEGER NOT NULL REFERENCES providers(id),
    
    -- The actual price at this point in time
    price NUMERIC(20, 8) NOT NULL,
    
    -- Context (if available from API)
    is_floor_listing BOOLEAN DEFAULT FALSE,
    listing_count INTEGER,
    
    PRIMARY KEY (time, gift_instance_id, provider_id)
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('price_snapshots', 'time',
    chunk_time_interval => INTERVAL '1 day',
    if_not_exists => TRUE
);

-- Compression policy
ALTER TABLE price_snapshots SET (
    timescaledb.compress,
    timescaledb.compress_segmentby = 'gift_instance_id,provider_id'
);

SELECT add_compression_policy('price_snapshots', INTERVAL '7 days');

-- Retention policy
SELECT add_retention_policy('price_snapshots', INTERVAL '90 days');

-- Indexes
CREATE INDEX idx_price_snapshots_gift_time 
    ON price_snapshots(gift_instance_id, time DESC);
    
CREATE INDEX idx_price_snapshots_provider_time 
    ON price_snapshots(provider_id, time DESC);
```

**🔄 MASSIVE CHANGE**: Normalized provider prices
- ❌ Old: 4 columns (price_getgems, price_mrkt, price_portals, price_tonnel)
- ✅ New: 1 column (price) + provider_id foreign key
- ✅ Impact: Adding 10 new providers = INSERT rows, not ALTER TABLE

**Trade-off Analysis:**

| Aspect | v1.0 (Columns) | v2.0 (Normalized) |
|--------|----------------|-------------------|
| Add provider | ALTER TABLE | INSERT INTO providers |
| Storage | Sparse (many NULLs) | Compact (only existing data) |
| Query single provider | `WHERE price_getgems IS NOT NULL` | `WHERE provider_id = 1` |
| Query all providers | List all columns | `GROUP BY provider_id` |
| Schema flexibility | ❌ Rigid | ✅ Flexible |
| Write performance | ✅ Single row | ⚠️ Multiple rows |
| Query performance | ✅ Simpler for pivots | ⚠️ Need JOINs |

**Verdict**: Normalization wins for production systems
- v1.0 optimizes for read simplicity (premature optimization)
- v2.0 optimizes for maintainability and extensibility
- Query performance difference is negligible with proper indexes
- **For production SaaS**, schema flexibility >>> marginal query speed


#### 2.2.6 Sale Events Table (Redesigned)
```sql
CREATE TABLE sale_events (
    id BIGSERIAL,
    time TIMESTAMPTZ NOT NULL,
    
    gift_instance_id INTEGER NOT NULL REFERENCES gift_instances(id) ON DELETE CASCADE,
    provider_id INTEGER NOT NULL REFERENCES providers(id),
    
    price NUMERIC(20, 8) NOT NULL,
    
    -- Transaction metadata (if available)
    buyer_address VARCHAR(255),
    seller_address VARCHAR(255),
    transaction_hash VARCHAR(255),
    
    -- Flags
    is_best_deal BOOLEAN DEFAULT FALSE,
    
    -- Source tracking
    unix_timestamp BIGINT NOT NULL,
    
    PRIMARY KEY (time, gift_instance_id, provider_id, unix_timestamp)
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('sale_events', 'time',
    chunk_time_interval => INTERVAL '1 day',
    if_not_exists => TRUE
);

-- Indexes
CREATE INDEX idx_sale_events_gift_time 
    ON sale_events(gift_instance_id, time DESC);
    
CREATE INDEX idx_sale_events_provider_time 
    ON sale_events(provider_id, time DESC);
    
CREATE INDEX idx_sale_events_unix 
    ON sale_events(unix_timestamp);
```

**🔄 CHANGE**: Renamed from sales_history + normalized providers
- ✅ Renamed to sale_events (clearer semantic meaning)
- ✅ Normalized provider_id
- ✅ Changed: telegram_gift_id → gift_instance_id
- ✅ Impact: Consistent with price_snapshots design

**Immutability Principle:**
- Sale events are **immutable** once recorded
- No UPDATE statements, only INSERT
- Historical record of what actually happened
- Can be replayed to reconstruct market state

#### 2.2.7 Gift Attributes Table (Unchanged)
```sql
CREATE TABLE gift_attributes (
    id SERIAL PRIMARY KEY,
    gift_instance_id INTEGER REFERENCES gift_instances(id) ON DELETE CASCADE,
    
    attribute_type VARCHAR(50) NOT NULL,
    attribute_name VARCHAR(100) NOT NULL,
    rarity_percent NUMERIC(5, 2),
    media_url TEXT,
    
    UNIQUE(gift_instance_id, attribute_type, attribute_name)
);

CREATE INDEX idx_gift_attributes_gift ON gift_attributes(gift_instance_id);
CREATE INDEX idx_gift_attributes_type ON gift_attributes(attribute_type);
```

**✅ KEPT AS IS**: This design is correct
- Properly normalized
- Clear relationships
- No redundancy


#### 2.2.8 Market Metrics Views (Computed)
```sql
-- Current floor prices per provider
CREATE MATERIALIZED VIEW current_floor_prices AS
SELECT DISTINCT ON (gi.id, p.id)
    gi.id as gift_instance_id,
    p.id as provider_id,
    p.name as provider_name,
    ps.price as floor_price,
    ps.time as price_time
FROM gift_instances gi
CROSS JOIN providers p
LEFT JOIN LATERAL (
    SELECT price, time
    FROM price_snapshots
    WHERE gift_instance_id = gi.id
      AND provider_id = p.id
      AND time > NOW() - INTERVAL '1 hour'
    ORDER BY time DESC
    LIMIT 1
) ps ON true
WHERE gi.is_hidden = FALSE;

CREATE UNIQUE INDEX idx_current_floor_prices 
    ON current_floor_prices(gift_instance_id, provider_id);

-- Refresh strategy: Every 5 minutes via worker
-- REFRESH MATERIALIZED VIEW CONCURRENTLY current_floor_prices;


-- Collection statistics
CREATE MATERIALIZED VIEW collection_stats AS
SELECT 
    c.id as collection_id,
    c.name as collection_name,
    
    -- Compute floor from actual market data
    MIN(cfp.floor_price) as floor_price,
    AVG(cfp.floor_price) as avg_price,
    
    -- Counts
    COUNT(DISTINCT gi.id) as total_gifts,
    COUNT(DISTINCT gi.id) FILTER (WHERE gi.is_hidden = FALSE) as visible_gifts,
    
    -- Last update
    MAX(cfp.price_time) as last_price_update
FROM collections c
JOIN gift_instances gi ON gi.collection_id = c.id
LEFT JOIN current_floor_prices cfp ON cfp.gift_instance_id = gi.id
WHERE gi.is_hidden = FALSE
GROUP BY c.id, c.name;

CREATE UNIQUE INDEX idx_collection_stats ON collection_stats(collection_id);
```

**🆕 NEW PATTERN**: Materialized views for computed metrics
- ✅ Source of truth: price_snapshots table
- ✅ Computed values: materialized views (refreshed periodically)
- ✅ Impact: No denormalization, but still fast reads
- ✅ Trade-off: Slightly stale (5 min lag), but consistent

**Why Materialized Views?**
- Alternative to denormalized columns
- Can be rebuilt from source data
- Refreshed on schedule (faster than live queries)
- PostgreSQL built-in, well-tested

#### 2.2.9 TimescaleDB Continuous Aggregates
```sql
-- Hourly price aggregates (for charts)
CREATE MATERIALIZED VIEW price_snapshots_hourly
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 hour', time) AS hour,
    gift_instance_id,
    provider_id,
    
    AVG(price) as avg_price,
    MIN(price) as min_price,
    MAX(price) as max_price,
    
    COUNT(*) as snapshot_count
FROM price_snapshots
GROUP BY hour, gift_instance_id, provider_id;

-- Daily aggregates (for historical analysis)
CREATE MATERIALIZED VIEW price_snapshots_daily
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 day', time) AS day,
    gift_instance_id,
    provider_id,
    
    AVG(price) as avg_price,
    MIN(price) as min_price,
    MAX(price) as max_price,
    STDDEV(price) as volatility,
    
    COUNT(*) as snapshot_count
FROM price_snapshots
GROUP BY day, gift_instance_id, provider_id;

-- Sales volume by hour
CREATE MATERIALIZED VIEW sales_volume_hourly
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 hour', time) AS hour,
    gift_instance_id,
    provider_id,
    
    SUM(price) as volume,
    COUNT(*) as sales_count,
    AVG(price) as avg_sale_price
FROM sale_events
GROUP BY hour, gift_instance_id, provider_id;
```

**✅ KEPT**: Continuous aggregates are correct
- TimescaleDB automatically maintains these
- Much faster than querying raw data
- Essential for time-series analytics


#### 2.2.10 User Tables (Minor Changes)
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    telegram_username VARCHAR(100),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    
    language_code VARCHAR(10) DEFAULT 'en',
    timezone VARCHAR(50) DEFAULT 'UTC',
    
    is_premium BOOLEAN DEFAULT FALSE,
    premium_expires_at TIMESTAMPTZ,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    last_active_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX idx_users_telegram ON users(telegram_id);

-- Watchlists
CREATE TABLE watchlists (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    gift_instance_id INTEGER REFERENCES gift_instances(id) ON DELETE CASCADE,
    
    added_at TIMESTAMPTZ DEFAULT NOW(),
    notes TEXT,
    
    UNIQUE(user_id, gift_instance_id)
);

CREATE INDEX idx_watchlists_user ON watchlists(user_id);

-- Alerts
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    gift_instance_id INTEGER REFERENCES gift_instances(id) ON DELETE CASCADE,
    provider_id INTEGER REFERENCES providers(id),
    
    alert_type VARCHAR(50) NOT NULL,
    threshold_value NUMERIC(20, 8),
    
    is_active BOOLEAN DEFAULT TRUE,
    is_triggered BOOLEAN DEFAULT FALSE,
    triggered_at TIMESTAMPTZ,
    triggered_price NUMERIC(20, 8),
    
    notification_sent BOOLEAN DEFAULT FALSE,
    notification_sent_at TIMESTAMPTZ,
    
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ
);

CREATE INDEX idx_alerts_user ON alerts(user_id);
CREATE INDEX idx_alerts_gift ON alerts(gift_instance_id);
CREATE INDEX idx_alerts_active ON alerts(is_active, is_triggered) 
    WHERE is_active = TRUE AND is_triggered = FALSE;
```

**🔄 CHANGES**:
- ❌ Removed: `alerts_count`, `queries_count` from users (denormalized counters)
- ✅ Changed: `gift_id` → `gift_instance_id` (consistency)
- ✅ Added: `provider_id` to alerts (alert on specific marketplace)
- ❌ Removed: `added_price` from watchlists (can query from price_snapshots)

**Rationale**: No denormalized counters
- Counters drift out of sync
- Can compute on demand: `SELECT COUNT(*) FROM alerts WHERE user_id = ?`
- If performance issue, use materialized view


### 2.3 Critical Decision: AI Insights Storage

#### ❌ ISSUE in v1.0: Database Table for Cache Data
```sql
-- v1.0 design (WRONG)
CREATE TABLE ai_insights (
    id SERIAL PRIMARY KEY,
    gift_id INTEGER REFERENCES gifts(id),
    trend VARCHAR(20),
    risk_level VARCHAR(20),
    reasoning TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ DEFAULT NOW() + INTERVAL '15 minutes'  -- ❌ TTL in DB
);
```

**Why This Is WRONG:**
1. **PostgreSQL is not a cache**: Database tables for 15-minute TTL data
2. **Growth problem**: Millions of AI insight records accumulate
3. **Cleanup burden**: Need VACUUM, cleanup jobs for expired records
4. **Wrong tool**: Using RDBMS for key-value cache
5. **Query overhead**: Additional JOINs for ephemeral data
6. **Index pollution**: Indexes grow with cache data

**Impact on Production:**
- Database bloat from cache data
- VACUUM overhead
- Wasted IOPS on throwaway data
- Backup/restore includes cache (wasted space)

#### ✅ SOLUTION v2.0: Redis-Only AI Cache
```python
# Redis keys with TTL
REDIS_KEY = f"ai:insight:{gift_instance_id}:{insight_type}"
TTL = 900  # 15 minutes

# Store
await redis.setex(REDIS_KEY, TTL, json.dumps(insight_data))

# Retrieve
cached = await redis.get(REDIS_KEY)
if cached:
    return json.loads(cached)
```

**Why This Is CORRECT:**
1. ✅ **Redis built for caching**: Native TTL, LRU eviction
2. ✅ **Zero cleanup needed**: Expires automatically
3. ✅ **Fast access**: In-memory, microsecond latency
4. ✅ **No database pollution**: PostgreSQL stays clean
5. ✅ **Proper separation**: Cache vs persistent data

**Trade-off Analysis:**

| Aspect | v1.0 (PostgreSQL) | v2.0 (Redis) |
|--------|-------------------|--------------|
| Persistence | Survives restarts | Lost on restart |
| Query capability | Can JOIN, filter | Key-value only |
| TTL handling | Manual cleanup | Automatic |
| Performance | Disk I/O | Memory |
| Database bloat | ❌ Yes | ✅ No |
| Backup overhead | ❌ Yes | ✅ No |
| Cost | Storage cost | Memory cost |

**Decision**: Redis-only for AI insights
- ✅ AI insights are **ephemeral by nature** (15 min TTL)
- ✅ Losing cache on restart is acceptable (regenerate on demand)
- ✅ No need to query historical AI insights
- ✅ Keep PostgreSQL for data that matters

**Exception**: If business requires AI insight history (audit trail, A/B testing), create separate table:
```sql
CREATE TABLE ai_insight_audit_log (
    id BIGSERIAL PRIMARY KEY,
    gift_instance_id INTEGER,
    insight_type VARCHAR(50),
    insight_data JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);
-- Partition by month for manageable growth
```


### 2.4 Updated Entity Relationship Diagram

```
┌─────────────┐
│ collections │
└──────┬──────┘
       │
       ├──< gift_models ──┐
       │                  │
       └──────────────────┼──< gift_instances ──< gift_attributes
                          │         │
                          │         ├──< price_snapshots >── providers
                          │         │
                          │         └──< sale_events >─────── providers
                          │
┌─────────┐               │
│  users  │               │
└────┬────┘               │
     ├──< watchlists >────┘
     │
     └──< alerts >─────────┘


VIEWS (Computed):
- current_floor_prices (from price_snapshots)
- collection_stats (from gift_instances + price_snapshots)
- price_snapshots_hourly (TimescaleDB continuous aggregate)
- price_snapshots_daily (TimescaleDB continuous aggregate)
- sales_volume_hourly (TimescaleDB continuous aggregate)

REDIS (Ephemeral Cache):
- ai:insight:{gift_id}:{type} (TTL: 15 min)
- api:response:{endpoint}:{params} (TTL: 5-10 min)
- ratelimit:{user_id}:{endpoint} (TTL: 1 min)
```

### 2.5 Schema Size Estimation

**Growth projections (1 year):**

| Table | Rows | Size | Compression |
|-------|------|------|-------------|
| collections | 200 | <1 MB | N/A |
| gift_models | 5,000 | <5 MB | N/A |
| gift_instances | 1,000,000 | ~200 MB | N/A |
| gift_attributes | 3,000,000 | ~500 MB | N/A |
| providers | 10 | <1 KB | N/A |
| price_snapshots | 50M | ~10 GB → 1 GB | ✅ 90% |
| sale_events | 5M | ~1 GB → 100 MB | ✅ 90% |
| users | 10,000 | ~5 MB | N/A |
| watchlists | 50,000 | ~5 MB | N/A |
| alerts | 20,000 | ~2 MB | N/A |

**Total**: ~2 GB compressed (vs ~20 GB uncompressed)

**Impact of normalization:**
- v1.0: 4 provider columns × sparse data = waste
- v2.0: Only store actual prices = efficiency
- **Savings**: ~30% less storage


---

## 3. Source of Truth Analysis

### 3.1 Data Classification

Every field must be classified as ONE of:
- **Source of Truth** (authoritative, never derived)
- **Cached** (copy of source for performance, can be regenerated)
- **Computed** (calculated from other data, can be recomputed)
- **Historical Snapshot** (point-in-time record, immutable)

### 3.2 Field-by-Field Analysis

#### Collections
| Field | Classification | Source | Notes |
|-------|----------------|--------|-------|
| name | **Source of Truth** | Gift Asset API | Immutable |
| total_supply | **Source of Truth** | Gift Asset API | Updated daily |
| ~~floor_price~~ | ❌ REMOVED | N/A | Compute from price_snapshots |
| ~~volume_24h~~ | ❌ REMOVED | N/A | Compute from sale_events |

#### Gift Instances
| Field | Classification | Source | Notes |
|-------|----------------|--------|-------|
| telegram_gift_id | **Source of Truth** | Gift Asset API | Immutable |
| telegram_gift_name | **Source of Truth** | Gift Asset API | Immutable |
| image_url | **Source of Truth** | Gift Asset API | Rarely changes |
| rarity_score | **Cached (Computed)** | Computed from attributes | For performance |
| ~~current_floor_price~~ | ❌ REMOVED | N/A | Query price_snapshots |
| ~~last_sale_price~~ | ❌ REMOVED | N/A | Query sale_events |

**Decision**: Keep rarity_score cached
- **Rationale**: Expensive to compute (multi-factor calculation)
- **Trade-off**: Slight staleness vs query performance
- **Mitigation**: Recompute daily via worker
- **Alternative considered**: Compute on every read → too slow

#### Price Snapshots
| Field | Classification | Source | Notes |
|-------|----------------|--------|-------|
| time | **Historical Snapshot** | Worker timestamp | Immutable |
| price | **Historical Snapshot** | Gift Asset API | Immutable |
| gift_instance_id | **Historical Snapshot** | Reference | Immutable |
| provider_id | **Historical Snapshot** | Reference | Immutable |

**Key principle**: APPEND-ONLY
- Never UPDATE price_snapshots
- Never DELETE (except retention policy)
- Immutable event log

#### Sale Events
| Field | Classification | Source | Notes |
|-------|----------------|--------|-------|
| time | **Historical Snapshot** | Gift Asset API | Immutable |
| price | **Historical Snapshot** | Gift Asset API | Immutable |
| unix_timestamp | **Historical Snapshot** | Gift Asset API | For dedup |

**Key principle**: APPEND-ONLY
- Sales are facts that occurred
- Never change history
- Duplicate detection via unix_timestamp

#### Materialized Views
| View | Classification | Source | Refresh |
|------|----------------|--------|---------|
| current_floor_prices | **Cached** | price_snapshots | 5 min |
| collection_stats | **Cached** | multiple tables | 15 min |
| price_snapshots_hourly | **Cached** | price_snapshots | Auto (TimescaleDB) |

### 3.3 Data Flow Rules

```
Gift Asset API (Source of Truth)
        ↓
  Immutable Tables (price_snapshots, sale_events)
        ↓
  Materialized Views (current_floor_prices)
        ↓
  Application Layer (compute metrics)
        ↓
  Redis Cache (ai:insights, api:responses)
        ↓
  User Response
```

**Rules:**
1. **Never bypass source**: Don't store API data without recording in database first
2. **Never update immutable**: price_snapshots and sale_events are INSERT-only
3. **Recompute, don't cache in DB**: Computed metrics go to views or Redis, not table columns
4. **Refresh materialized views**: Automated job, not on-demand
5. **Invalidate Redis on source change**: Price update → invalidate related cache keys

