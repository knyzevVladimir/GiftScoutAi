# GiftScoutAI Architecture

## 1. Overview

### 1.1 Project Description
GiftScoutAI is an AI-powered analytical platform for the Telegram Gifts NFT market. It provides real-time market intelligence, trend detection, and trading signals through both a Telegram bot and web dashboard.

### 1.2 Core Objectives
- **Market Tracking**: Monitor real-time prices and market activity for Telegram Gift NFTs
- **Trend Discovery**: Identify market movements before they become mainstream
- **AI-Powered Insights**: Provide intelligent market analysis using LLMs
- **Multi-Platform Access**: Support both Telegram bot and web dashboard interfaces

### 1.3 Technology Stack

**Backend:**
- Python 3.11+
- FastAPI (REST API framework)
- aiogram 3.x (Telegram bot framework)
- SQLAlchemy 2.x (ORM)
- PostgreSQL 15+ (primary database)
- TimescaleDB (time-series extension)
- Redis (caching and session management)

**AI & Analytics:**
- OpenRouter API (LLM gateway)
- DeepSeek models (cost-effective AI analysis)

**Frontend:**
- React 18
- TypeScript
- Vite (build tool)
- TailwindCSS

**Infrastructure:**
- Docker & Docker Compose
- Background workers (APScheduler)


## 2. System Architecture

### 2.1 High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Client Layer                         │
├──────────────────────┬──────────────────────────────────────┤
│  Telegram Bot        │    Web Dashboard (React)             │
└──────────┬───────────┴────────────────┬─────────────────────┘
           │                            │
           └────────────┬───────────────┘
                        │
           ┌────────────▼───────────────┐
           │     FastAPI Backend        │
           │   (REST API + Bot Logic)   │
           └────────────┬───────────────┘
                        │
        ┌───────────────┼───────────────┐
        │               │               │
   ┌────▼────┐    ┌────▼────┐    ┌────▼────┐
   │  Redis  │    │ Postgres │    │ OpenRouter│
   │ Cache   │    │TimescaleDB    │ AI/LLM   │
   └─────────┘    └────┬────┘    └──────────┘
                       │
              ┌────────▼────────┐
              │ Background Jobs │
              │  (Data Sync)    │
              └────────┬────────┘
                       │
              ┌────────▼────────┐
              │  Gift Asset API │
              │ (External Data) │
              └─────────────────┘
```

### 2.2 Core Components

1. **API Layer**: FastAPI endpoints for web dashboard and internal services
2. **Bot Layer**: Telegram bot handlers using aiogram for user interactions
3. **Service Layer**: Business logic (analytics, AI, market data processing)
4. **Data Layer**: Repositories for database access
5. **Worker Layer**: Background jobs for data ingestion and processing
6. **Integration Layer**: External API clients (Gift Asset, OpenRouter)


## 3. Backend Architecture

### 3.1 Folder Structure

```
app/
├── __init__.py
├── main.py                    # FastAPI application entry point
├── config.py                  # Configuration management
│
├── api/                       # REST API Layer
│   ├── __init__.py
│   ├── deps.py               # FastAPI dependencies
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── gifts.py          # Gift endpoints
│   │   ├── analytics.py      # Analytics endpoints
│   │   ├── collections.py    # Collection endpoints
│   │   ├── users.py          # User management
│   │   └── alerts.py         # Alert endpoints
│   └── schemas/              # Pydantic models
│       ├── __init__.py
│       ├── gift.py
│       ├── analytics.py
│       ├── user.py
│       └── alert.py
│
├── bot/                       # Telegram Bot Layer
│   ├── __init__.py
│   ├── main.py               # Bot entry point
│   ├── handlers/             # Command handlers
│   │   ├── __init__.py
│   │   ├── start.py
│   │   ├── search.py
│   │   ├── watchlist.py
│   │   ├── alerts.py
│   │   └── analytics.py
│   ├── keyboards/            # Inline keyboards
│   │   ├── __init__.py
│   │   └── menus.py
│   └── middlewares/          # Bot middlewares
│       ├── __init__.py
│       └── auth.py
│
├── services/                  # Business Logic Layer
│   ├── __init__.py
│   ├── gift_service.py       # Gift operations
│   ├── analytics_service.py  # Market analytics
│   ├── alert_service.py      # Alert management
│   ├── user_service.py       # User operations
│   │
│   ├── ai/                   # AI Integration
│   │   ├── __init__.py
│   │   ├── client.py         # OpenRouter client
│   │   ├── prompts.py        # LLM prompts
│   │   ├── analyzers/
│   │   │   ├── __init__.py
│   │   │   ├── trend_analyzer.py
│   │   │   ├── risk_analyzer.py
│   │   │   └── gift_finder.py
│   │   └── schemas.py        # AI response models
│   │
│   └── market/               # Market Data Integration
│       ├── __init__.py
│       ├── gift_asset_client.py
│       ├── etl.py           # Extract, Transform, Load
│       └── scheduler.py     # Background jobs
│
├── database/                 # Data Access Layer
│   ├── __init__.py
│   ├── database.py          # DB connection
│   ├── models.py            # SQLAlchemy models
│   └── repositories/        # Repository pattern
│       ├── __init__.py
│       ├── gift_repository.py
│       ├── price_repository.py
│       ├── user_repository.py
│       └── alert_repository.py
│
├── core/                    # Core utilities
│   ├── __init__.py
│   ├── cache.py            # Redis operations
│   ├── security.py         # Auth utilities
│   └── utils.py            # Helper functions
│
└── workers/                # Background workers
    ├── __init__.py
    ├── price_updater.py   # Price sync worker
    ├── alert_checker.py   # Alert monitoring
    └── analytics_worker.py # Pre-compute analytics
```


### 3.2 Service Responsibilities

**GiftService**
- Fetch gift details from database
- Search and filter gifts
- Manage gift metadata
- Calculate rarity scores

**AnalyticsService**
- Calculate price trends (7d, 30d changes)
- Volume analysis
- Identify trending collections
- Detect price anomalies
- Generate market signals

**AlertService**
- Create price alerts for users
- Check alert conditions
- Send notifications via Telegram
- Alert history tracking

**UserService**
- User registration and profile management
- Watchlist management
- User preferences
- Subscription tracking

**AI/AnalyticsEngine**
- Trend prediction using LLM
- Risk assessment
- Gift recommendations
- Market sentiment analysis
- Natural language query processing

**MarketDataService**
- Fetch data from Gift Asset API
- Data normalization
- Historical data backfill
- Handle API rate limits
- Duplicate detection


## 4. Database Design

### 4.1 Entity Relationship Overview

```
collections ──┐
              ├──< gifts ──< gift_prices (TimescaleDB hypertable)
              │      │
              │      └──< gift_attributes
              │
users ──< watchlists >──┘
  │
  └──< alerts
  └──< user_sessions
```

### 4.2 Table Schemas

#### 4.2.1 Collections Table
```sql
CREATE TABLE collections (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,          -- e.g., "Lunar Snake"
    short_name VARCHAR(50),                     -- e.g., "lunarsnake"
    description TEXT,
    total_supply INTEGER,                       -- Total minted
    unique_owners INTEGER,                      -- Number of holders
    floor_price NUMERIC(20, 8),                 -- Current floor
    market_cap NUMERIC(20, 8),                  -- Total market value
    volume_24h NUMERIC(20, 8),                  -- 24h volume
    health_index NUMERIC(5, 2),                 -- Health score (0-100)
    is_premarket BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_collections_name ON collections(name);
CREATE INDEX idx_collections_floor ON collections(floor_price DESC);
CREATE INDEX idx_collections_volume ON collections(volume_24h DESC);
```

#### 4.2.2 Gifts Table
```sql
CREATE TABLE gifts (
    id SERIAL PRIMARY KEY,
    collection_id INTEGER REFERENCES collections(id) ON DELETE CASCADE,
    telegram_gift_id BIGINT UNIQUE NOT NULL,    -- Telegram's unique ID
    telegram_gift_name VARCHAR(100) UNIQUE NOT NULL, -- e.g., "LunarSnake-140643"
    telegram_gift_number INTEGER,               -- Serial number
    telegram_gift_title VARCHAR(255),           -- Display name
    telegram_nft_url TEXT,                      -- t.me/nft/... link
    
    -- Media
    image_url TEXT,                             -- Fragment image URL
    lottie_url TEXT,                            -- Animation URL
    
    -- Rarity Information
    rarity_tier VARCHAR(50),                    -- Common, Rare, Epic, Legendary
    rarity_score NUMERIC(10, 2),                -- Calculated score
    rarity_index NUMERIC(20, 10),               -- Market rarity
    
    -- Market Data
    current_floor_price NUMERIC(20, 8),         -- Current market floor
    last_sale_price NUMERIC(20, 8),             -- Last transaction
    last_sale_time TIMESTAMP WITH TIME ZONE,
    
    -- Metadata
    total_amount INTEGER,                       -- Total minted of this type
    is_hidden BOOLEAN DEFAULT FALSE,
    is_upgraded BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_gifts_collection ON gifts(collection_id);
CREATE INDEX idx_gifts_telegram_id ON gifts(telegram_gift_id);
CREATE INDEX idx_gifts_name ON gifts(telegram_gift_name);
CREATE INDEX idx_gifts_rarity ON gifts(rarity_score DESC);
CREATE INDEX idx_gifts_floor_price ON gifts(current_floor_price);
```


#### 4.2.3 Gift Attributes Table
```sql
CREATE TABLE gift_attributes (
    id SERIAL PRIMARY KEY,
    gift_id INTEGER REFERENCES gifts(id) ON DELETE CASCADE,
    attribute_type VARCHAR(50) NOT NULL,        -- MODEL, BACKDROP, SYMBOL
    attribute_name VARCHAR(100) NOT NULL,       -- e.g., "Hellspawn", "Chocolate"
    rarity_percent NUMERIC(5, 2),               -- 0.5 = 0.5%
    media_url TEXT,
    
    UNIQUE(gift_id, attribute_type, attribute_name)
);

CREATE INDEX idx_gift_attributes_gift ON gift_attributes(gift_id);
CREATE INDEX idx_gift_attributes_type ON gift_attributes(attribute_type);
```

#### 4.2.4 Gift Prices (TimescaleDB Hypertable)
**Purpose**: Store time-series price data for trend analysis and historical tracking.

```sql
CREATE TABLE gift_prices (
    time TIMESTAMPTZ NOT NULL,
    gift_id INTEGER NOT NULL REFERENCES gifts(id) ON DELETE CASCADE,
    collection_id INTEGER NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
    
    -- Provider-specific prices
    price_getgems NUMERIC(20, 8),
    price_mrkt NUMERIC(20, 8),
    price_portals NUMERIC(20, 8),
    price_tonnel NUMERIC(20, 8),
    
    -- Aggregated metrics
    floor_price NUMERIC(20, 8),                 -- Min across providers
    avg_price NUMERIC(20, 8),                   -- Average
    
    -- Volume metrics
    sales_count_24h INTEGER,
    volume_24h NUMERIC(20, 8),
    
    -- Market data
    model_floor NUMERIC(20, 8),                 -- Floor for this model
    collection_floor NUMERIC(20, 8)             -- Collection floor at time
);

-- Convert to TimescaleDB hypertable
SELECT create_hypertable('gift_prices', 'time');

-- Indexes for fast queries
CREATE INDEX idx_gift_prices_gift_time ON gift_prices(gift_id, time DESC);
CREATE INDEX idx_gift_prices_collection_time ON gift_prices(collection_id, time DESC);
CREATE INDEX idx_gift_prices_time ON gift_prices(time DESC);

-- Data retention policy: keep raw data for 90 days
SELECT add_retention_policy('gift_prices', INTERVAL '90 days');

-- Continuous aggregates for performance
CREATE MATERIALIZED VIEW gift_prices_hourly
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 hour', time) AS hour,
    gift_id,
    collection_id,
    AVG(floor_price) as avg_floor,
    MIN(floor_price) as min_floor,
    MAX(floor_price) as max_floor,
    SUM(volume_24h) as total_volume
FROM gift_prices
GROUP BY hour, gift_id, collection_id;

CREATE MATERIALIZED VIEW collection_prices_daily
WITH (timescaledb.continuous) AS
SELECT 
    time_bucket('1 day', time) AS day,
    collection_id,
    AVG(collection_floor) as avg_floor,
    MIN(collection_floor) as min_floor,
    MAX(collection_floor) as max_floor,
    SUM(volume_24h) as total_volume,
    COUNT(DISTINCT gift_id) as active_gifts
FROM gift_prices
GROUP BY day, collection_id;
```


#### 4.2.5 Sales History Table
```sql
CREATE TABLE sales_history (
    id SERIAL PRIMARY KEY,
    gift_id INTEGER REFERENCES gifts(id) ON DELETE CASCADE,
    telegram_gift_id BIGINT NOT NULL,
    collection_id INTEGER REFERENCES collections(id),
    
    price NUMERIC(20, 8) NOT NULL,
    provider VARCHAR(50) NOT NULL,              -- getgems, mrkt, portals, tonnel
    
    sale_time TIMESTAMP WITH TIME ZONE NOT NULL,
    unix_timestamp BIGINT,
    
    -- Additional context
    is_best_deal BOOLEAN DEFAULT FALSE,         -- Flagged as good deal
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_sales_gift ON sales_history(gift_id, sale_time DESC);
CREATE INDEX idx_sales_collection ON sales_history(collection_id, sale_time DESC);
CREATE INDEX idx_sales_time ON sales_history(sale_time DESC);
CREATE INDEX idx_sales_provider ON sales_history(provider, sale_time DESC);
```

#### 4.2.6 Users Table
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    telegram_id BIGINT UNIQUE NOT NULL,
    telegram_username VARCHAR(100),
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    
    -- Preferences
    language_code VARCHAR(10) DEFAULT 'en',
    timezone VARCHAR(50) DEFAULT 'UTC',
    
    -- Subscription
    is_premium BOOLEAN DEFAULT FALSE,
    subscription_expires_at TIMESTAMP WITH TIME ZONE,
    
    -- Stats
    alerts_count INTEGER DEFAULT 0,
    queries_count INTEGER DEFAULT 0,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    last_active_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

CREATE INDEX idx_users_telegram ON users(telegram_id);
CREATE INDEX idx_users_username ON users(telegram_username);
```

#### 4.2.7 Watchlists Table
```sql
CREATE TABLE watchlists (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    gift_id INTEGER REFERENCES gifts(id) ON DELETE CASCADE,
    
    -- Entry metadata
    added_price NUMERIC(20, 8),                 -- Price when added
    added_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    
    -- User notes
    notes TEXT,
    
    UNIQUE(user_id, gift_id)
);

CREATE INDEX idx_watchlists_user ON watchlists(user_id);
CREATE INDEX idx_watchlists_gift ON watchlists(gift_id);
```


#### 4.2.8 Alerts Table
```sql
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    gift_id INTEGER REFERENCES gifts(id) ON DELETE CASCADE,
    
    -- Alert configuration
    alert_type VARCHAR(50) NOT NULL,            -- PRICE_BELOW, PRICE_ABOVE, VOLUME_SPIKE, TREND_CHANGE
    threshold_value NUMERIC(20, 8),             -- Price threshold or volume multiplier
    
    -- Status
    is_active BOOLEAN DEFAULT TRUE,
    is_triggered BOOLEAN DEFAULT FALSE,
    triggered_at TIMESTAMP WITH TIME ZONE,
    triggered_price NUMERIC(20, 8),
    
    -- Notification
    notification_sent BOOLEAN DEFAULT FALSE,
    notification_sent_at TIMESTAMP WITH TIME ZONE,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE          -- Optional expiration
);

CREATE INDEX idx_alerts_user ON alerts(user_id);
CREATE INDEX idx_alerts_gift ON alerts(gift_id);
CREATE INDEX idx_alerts_active ON alerts(is_active, is_triggered) WHERE is_active = TRUE;
```

#### 4.2.9 AI Insights Table
```sql
CREATE TABLE ai_insights (
    id SERIAL PRIMARY KEY,
    gift_id INTEGER REFERENCES gifts(id) ON DELETE CASCADE,
    collection_id INTEGER REFERENCES collections(id),
    
    -- Analysis type
    insight_type VARCHAR(50) NOT NULL,          -- TREND, RISK, RECOMMENDATION, SIGNAL
    
    -- AI output
    trend VARCHAR(20),                           -- up, down, stable
    risk_level VARCHAR(20),                      -- low, medium, high
    recommendation VARCHAR(20),                  -- buy, hold, sell
    confidence_score NUMERIC(5, 2),              -- 0-100
    
    reasoning TEXT,                              -- LLM explanation
    key_factors JSONB,                           -- Array of factors
    
    -- Context data snapshot
    price_snapshot JSONB,                        -- Market data at analysis time
    
    -- Cache management
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() + INTERVAL '15 minutes'
);

CREATE INDEX idx_ai_insights_gift ON ai_insights(gift_id, created_at DESC);
CREATE INDEX idx_ai_insights_collection ON ai_insights(collection_id, created_at DESC);
CREATE INDEX idx_ai_insights_type ON ai_insights(insight_type);
CREATE INDEX idx_ai_insights_expires ON ai_insights(expires_at);
```

#### 4.2.10 User Sessions Table (Redis alternative)
```sql
CREATE TABLE user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,
    session_key VARCHAR(255) UNIQUE NOT NULL,
    session_data JSONB,
    
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    expires_at TIMESTAMP WITH TIME ZONE NOT NULL
);

CREATE INDEX idx_sessions_user ON user_sessions(user_id);
CREATE INDEX idx_sessions_key ON user_sessions(session_key);
CREATE INDEX idx_sessions_expires ON user_sessions(expires_at);
```


### 4.3 Key Database Decisions

**Why TimescaleDB for gift_prices?**
- Optimized for time-series data (prices change frequently)
- Automatic data compression saves storage
- Fast queries for time ranges (7d, 30d trends)
- Built-in continuous aggregates for hourly/daily summaries
- Retention policies for automatic data cleanup

**Why separate sales_history from gift_prices?**
- gift_prices: scheduled snapshots (every 5-10 minutes)
- sales_history: event-driven records (actual transactions)
- Different query patterns and retention needs
- sales_history tracks individual transactions, prices track market state

**Why JSONB for key_factors in ai_insights?**
- Flexible schema for different analysis types
- Efficient querying with GIN indexes
- Native PostgreSQL support without ORM complexity

**Index Strategy:**
- Primary lookups: gift_id, telegram_id, user_id
- Time-based queries: created_at DESC, time DESC
- Filtering: collection_id, is_active, alert_type
- Composite indexes for common query patterns


## 5. Data Pipeline

### 5.1 Data Flow Architecture

```
Gift Asset API
      │
      ├─ /api/v1/gifts/get_gifts_price_list (every 5 min)
      ├─ /api/v1/gifts/get_all_providers_sales_history (every 2 min)
      ├─ /api/v1/gifts/get_collections_metadata (daily)
      └─ /api/v1/gifts/get_gifts_collections_emission (hourly)
      │
      ▼
┌─────────────────────┐
│  Data Collector     │
│  (Background Worker)│
└──────────┬──────────┘
           │
           ├─ Validation
           ├─ Normalization
           ├─ Duplicate Check
           │
           ▼
┌─────────────────────┐
│   PostgreSQL        │
│   + TimescaleDB     │
└──────────┬──────────┘
           │
           ├─ Real-time updates
           ├─ Time-series storage
           │
           ▼
┌─────────────────────┐
│  Analytics Engine   │
│  (Trend Detection)  │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  AI Insight Gen     │
│  (OpenRouter/LLM)   │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│   Redis Cache       │
│   (15 min TTL)      │
└─────────────────────┘
```

### 5.2 Data Collection Strategy

#### 5.2.1 Gift Asset API Integration

**Price List Sync** (Every 5 minutes)
```python
# Endpoint: /api/v1/gifts/get_gifts_price_list
# Collects: Collection floor prices across all providers
# Storage: gift_prices (TimescaleDB)
# Rate: 288 requests/day
```

**Sales History Sync** (Every 2 minutes)
```python
# Endpoint: /api/v1/gifts/get_all_providers_sales_history
# Collects: Recent sales across all marketplaces
# Storage: sales_history table
# Rate: 720 requests/day
# Note: Check last_sync_timestamp to avoid duplicates
```

**Collection Metadata Sync** (Daily at 00:00 UTC)
```python
# Endpoint: /api/v1/gifts/get_collections_metadata
# Collects: Collections attributes, backdrops, models
# Storage: collections, gift_attributes
# Rate: 1 request/day
```

**Emission Stats Sync** (Hourly)
```python
# Endpoint: /api/v1/gifts/get_gifts_collections_emission
# Collects: Supply, holders, marketplace distribution
# Storage: collections (update stats)
# Rate: 24 requests/day
```

**Volume Stats Sync** (Every 10 minutes)
```python
# Endpoint: /api/v1/gifts/get_collections_volumes
# Collects: Real-time trading volume per collection
# Storage: gift_prices (volume_24h)
# Rate: 144 requests/day
```


#### 5.2.2 Worker Implementation

**Price Updater Worker**
```python
# app/workers/price_updater.py
# Frequency: Every 5 minutes
# Responsibility: Fetch and store current prices

Tasks:
1. Call Gift Asset API for price list
2. Validate data (check for nulls, outliers)
3. Insert into gift_prices with current timestamp
4. Update gifts.current_floor_price
5. Invalidate Redis cache for affected collections
```

**Sales Tracker Worker**
```python
# app/workers/sales_tracker.py
# Frequency: Every 2 minutes
# Responsibility: Track individual sales

Tasks:
1. Call Gift Asset API for recent sales
2. Check last_processed_timestamp to avoid duplicates
3. Insert new sales into sales_history
4. Update gifts.last_sale_price and last_sale_time
5. Trigger alert check if significant price change
```

**Analytics Processor Worker**
```python
# app/workers/analytics_processor.py
# Frequency: Every 15 minutes
# Responsibility: Calculate market metrics

Tasks:
1. Calculate 7d/30d price changes
2. Detect volume spikes (3x+ average)
3. Identify trending collections (price momentum)
4. Flag anomalies (sudden drops/pumps)
5. Update pre-computed analytics tables
```

**Alert Checker Worker**
```python
# app/workers/alert_checker.py
# Frequency: Every 3 minutes
# Responsibility: Monitor and trigger alerts

Tasks:
1. Query active alerts from database
2. Check current prices against thresholds
3. Mark triggered alerts
4. Send Telegram notifications via bot
5. Log notification delivery status
```

### 5.3 Error Handling & Resilience

**API Failures:**
- Retry with exponential backoff (3 attempts)
- Log failures to monitoring system
- Skip iteration if API is down, resume next cycle
- Store last successful sync timestamp

**Duplicate Prevention:**
- Use upsert (ON CONFLICT) for collections
- Check unix_timestamp for sales_history
- Track last_sync_time per worker

**Rate Limiting:**
- Respect Gift Asset API limits
- Implement request throttling
- Use Redis to track request quotas

**Data Validation:**
- Reject prices outside reasonable range (0.01 - 100,000 TON)
- Validate telegram_gift_id format
- Check for required fields before insert


## 6. Analytics Engine

### 6.1 Core Analytics Modules

#### 6.1.1 Price Trend Analysis
**Purpose**: Calculate price momentum and direction

**Metrics:**
- 24h price change (%)
- 7d price change (%)
- 30d price change (%)
- Current price vs 7d average
- Price volatility (standard deviation)

**Implementation:**
```python
# Using TimescaleDB time_bucket for efficiency
SELECT 
    gift_id,
    (last_price - first_price_7d) / first_price_7d * 100 as change_7d,
    stddev(price) as volatility_7d
FROM (
    SELECT 
        gift_id,
        LAST(floor_price, time) as last_price,
        FIRST(floor_price, time) as first_price_7d,
        floor_price
    FROM gift_prices
    WHERE time > NOW() - INTERVAL '7 days'
    GROUP BY gift_id
) 
GROUP BY gift_id;
```

#### 6.1.2 Volume Analysis
**Purpose**: Identify trading activity patterns

**Metrics:**
- 24h volume (TON)
- Volume vs 7d average
- Sales count 24h
- Volume spike detection (3x+ average)

**Signals:**
- High volume + price increase = Strong buying pressure
- High volume + price decrease = Panic selling
- Low volume + price stable = Consolidation

#### 6.1.3 Rarity Scoring
**Purpose**: Calculate objective rarity beyond base stats

**Factors:**
- Base rarity from attributes (from API)
- Market scarcity (total_amount vs collection size)
- Holder concentration (unique_owners)
- Premium attributes (flags from API)

**Formula:**
```
Rarity Score = base_score * (1 + scarcity_multiplier) * attribute_premium
where:
  scarcity_multiplier = (1 - total_amount/collection_supply)
  attribute_premium = 1.0 + (0.2 * premium_attribute_count)
```

#### 6.1.4 Trend Detection
**Purpose**: Identify emerging trends before mainstream

**Algorithm:**
1. Calculate price velocity (rate of change)
2. Compare current velocity to historical baseline
3. Factor in volume confirmation
4. Weight by collection health index

**Classification:**
- **Strong Uptrend**: +15%+ in 7d, volume 2x+
- **Moderate Uptrend**: +5-15% in 7d, volume stable
- **Sideways**: -5% to +5%, low volatility
- **Downtrend**: -5%+ in 7d


#### 6.1.5 Anomaly Detection
**Purpose**: Flag unusual market activity

**Anomalies to detect:**
- **Flash Crash**: Price drops 20%+ in <1 hour
- **Pump**: Price increases 50%+ in <6 hours
- **Volume Spike**: Volume 5x+ daily average
- **Sudden Listing**: New gift appearing with high volume
- **Floor Manipulation**: Rapid floor price changes with low volume

**Response:**
- Log to anomaly table
- Alert premium users
- Mark in AI context for analysis

### 6.2 Market Signals

**Signal Types:**
1. **Buy Signals**
   - Undervalued vs rarity score
   - Low floor + increasing volume
   - Positive 7d trend + whale accumulation
   
2. **Sell Signals**
   - Overvalued vs historical average
   - High floor + decreasing volume
   - Negative trend + distribution pattern

3. **Watch Signals**
   - Consolidation after uptrend (potential breakout)
   - New collection launch (early opportunity)
   - Volume spike without price movement

### 6.3 Health Index Calculation

**Collection Health Index** (0-100 score):
```
Components:
- Liquidity (30%): Volume / Market Cap ratio
- Distribution (25%): Unique holders / Supply
- Whale Concentration (20%): Top 30 holders ownership (inverse)
- Floor Stability (15%): Volatility over 30d (inverse)
- Market Cap (10%): Absolute size (normalized)

Health = (
    liquidity_score * 0.3 +
    distribution_score * 0.25 +
    (100 - whale_concentration) * 0.2 +
    (100 - volatility) * 0.15 +
    mcap_score * 0.1
)
```

**Usage:**
- Filter low-health collections from recommendations
- Risk assessment for AI insights
- Dashboard metrics


## 7. AI Analyst Architecture

### 7.1 AI Integration Strategy

**Philosophy**: LLM for interpretation, Backend for computation
- **Backend calculates**: Price changes, volumes, ratios, trends
- **LLM interprets**: Why trends occur, what it means, what to do

**Why this approach?**
- Prevents hallucination of numeric data
- Reduces token costs (send computed facts, not raw data)
- Ensures accuracy of quantitative analysis
- LLM focuses on qualitative insights

### 7.2 Data Preparation for LLM

**Context Package Structure:**
```json
{
  "gift": {
    "name": "LunarSnake-140643",
    "collection": "Lunar Snake",
    "rarity_tier": "Common",
    "rarity_score": 98.93
  },
  "current_market": {
    "floor_price": 1.84,
    "last_sale": 1.81,
    "volume_24h": 635,
    "sales_count_24h": 103
  },
  "historical_trends": {
    "price_change_24h": "+2.3%",
    "price_change_7d": "+8.7%",
    "price_change_30d": "-5.2%",
    "volume_vs_avg": "1.4x"
  },
  "market_signals": {
    "trend": "uptrend_moderate",
    "volume_pattern": "increasing",
    "floor_stability": "stable",
    "anomalies": []
  },
  "collection_health": {
    "health_index": 72.5,
    "unique_holders": 2594,
    "whale_concentration": 18.2
  }
}
```

**Token Optimization:**
- Pre-calculate all metrics backend-side
- Send only relevant time windows (7d focus)
- Omit raw price arrays (send aggregates)
- Use abbreviations in context (vol, mcap, etc.)


### 7.3 Prompt Architecture

**System Prompt** (stored in `app/services/ai/prompts.py`):
```
You are an expert analyst for Telegram Gifts NFT market.
Provide clear, actionable insights based on market data.
Use concise language. Focus on "why" and "what to do".
Never invent numbers - use only provided data.
```

**Analysis Prompts:**

**1. Trend Analysis**
```python
TREND_ANALYSIS_PROMPT = """
Analyze this Telegram Gift:

Gift: {gift_name}
Collection: {collection}
Rarity: {rarity_tier} (Score: {rarity_score})

Market Data:
- Current Floor: {floor_price} TON
- 24h Change: {change_24h}
- 7d Change: {change_7d}
- 30d Change: {change_30d}
- Volume 24h: {volume_24h} TON ({sales_count} sales)
- Volume vs Average: {volume_ratio}

Signals:
- Trend: {trend_signal}
- Health Index: {health_index}/100

Respond in JSON:
{{
  "trend": "up|down|stable",
  "risk_level": "low|medium|high",
  "recommendation": "buy|hold|sell",
  "confidence": 0-100,
  "reason": "2 sentence explanation",
  "key_factors": ["factor1", "factor2", "factor3"]
}}
"""
```

**2. Gift Finder (Natural Language Search)**
```python
GIFT_FINDER_PROMPT = """
User query: "{user_query}"

Available gifts matching criteria:
{filtered_gifts_summary}

Return top 5 matches as JSON:
{{
  "matches": [
    {{
      "gift_name": "...",
      "match_reason": "why it matches",
      "score": 0-100
    }}
  ]
}}
"""
```

**3. Collection Comparison**
```python
COLLECTION_COMPARE_PROMPT = """
Compare these collections:

Collection A: {collection_a_stats}
Collection B: {collection_b_stats}

Which is better for:
1. Short-term flip (1-7 days)
2. Long-term hold (30+ days)
3. Risk-averse investor

Return JSON with recommendations and reasoning.
"""
```

### 7.4 Response Validation

**Pydantic Schemas** (`app/services/ai/schemas.py`):
```python
from pydantic import BaseModel, Field, validator
from typing import Literal, List

class TrendAnalysis(BaseModel):
    trend: Literal["up", "down", "stable"]
    risk_level: Literal["low", "medium", "high"]
    recommendation: Literal["buy", "hold", "sell"]
    confidence: int = Field(ge=0, le=100)
    reason: str = Field(max_length=200)
    key_factors: List[str] = Field(max_items=5)
    
    @validator('reason')
    def validate_reason(cls, v):
        if len(v) < 20:
            raise ValueError("Reason too short")
        return v
```

**Why strict validation?**
- Ensures LLM output is structured
- Prevents malformed responses reaching users
- Easy error handling and fallbacks


### 7.5 Caching Strategy

**Two-Layer Cache:**

**1. Redis Cache (Primary)**
```python
# Key structure: ai:insight:{gift_id}:{insight_type}
# TTL: 15 minutes for trend analysis
# TTL: 5 minutes for real-time queries

Cache keys:
- "ai:trend:{gift_id}" → TrendAnalysis JSON
- "ai:collection_summary:{collection_id}" → Summary
- "ai:top_deals" → Top opportunities (global)
```

**2. Database Cache (Fallback)**
```sql
-- ai_insights table (already defined)
-- Stores AI responses with expiration
-- Survives Redis restarts
-- Queryable for analytics
```

**Cache Invalidation Rules:**
- Invalidate on price change >5%
- Invalidate on volume spike
- Invalidate on new sales data
- Max age: 15 minutes regardless

**Cost Optimization:**
- Cache hit rate target: >80%
- Average API cost per user: $0.01/day
- DeepSeek model: ~$0.0002 per request
- Expected 50-100 LLM calls per gift per day

### 7.6 Fallback Mechanisms

**If LLM fails:**
1. Try once more with exponential backoff
2. Return cached result if available (even if stale)
3. Return rule-based analysis:
   ```python
   # Simple trend classification without LLM
   if change_7d > 15 and volume_ratio > 2:
       return "Strong uptrend, high confidence"
   elif change_7d > 5:
       return "Moderate uptrend"
   else:
       return "Stable market"
   ```

**If LLM hallucinates numbers:**
- Validate all numeric claims against source data
- Flag response as "unverified" if mismatch
- Re-run with stricter prompt


## 8. Background Workers

### 8.1 Worker Schedule Overview

| Worker | Frequency | Priority | Avg Duration | Purpose |
|--------|-----------|----------|--------------|---------|
| price_updater | 5 min | High | 10-15s | Update floor prices |
| sales_tracker | 2 min | High | 5-10s | Track new sales |
| volume_updater | 10 min | Medium | 8-12s | Update volume metrics |
| analytics_processor | 15 min | Medium | 30-45s | Calculate trends |
| alert_checker | 3 min | High | 5-8s | Trigger user alerts |
| collection_sync | 24h | Low | 60-90s | Sync metadata |
| emission_sync | 1h | Low | 15-20s | Update supply stats |
| cache_cleaner | 1h | Low | 2-5s | Remove expired cache |

### 8.2 Worker Implementation

**Using APScheduler:**
```python
# app/workers/scheduler.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler()

# High-frequency workers
scheduler.add_job(
    price_updater,
    trigger=IntervalTrigger(minutes=5),
    id="price_updater",
    max_instances=1,
    replace_existing=True
)

scheduler.add_job(
    sales_tracker,
    trigger=IntervalTrigger(minutes=2),
    id="sales_tracker",
    max_instances=1
)

# Low-frequency workers
scheduler.add_job(
    collection_sync,
    trigger=CronTrigger(hour=0, minute=0),  # Daily at midnight
    id="collection_sync"
)

def start_workers():
    scheduler.start()
```

### 8.3 Worker Monitoring

**Metrics to Track:**
- Execution time per worker
- Success/failure rate
- Last successful run timestamp
- Records processed per run
- API errors encountered

**Logging Structure:**
```python
logger.info(
    "Worker completed",
    extra={
        "worker": "price_updater",
        "duration_ms": 12453,
        "records_updated": 2847,
        "errors": 0,
        "timestamp": "2026-07-14T12:00:00Z"
    }
)
```

**Health Checks:**
```python
# Endpoint: /health/workers
# Returns status of each worker
{
  "price_updater": {
    "status": "healthy",
    "last_run": "2026-07-14T12:00:00Z",
    "next_run": "2026-07-14T12:05:00Z",
    "avg_duration": "11.2s"
  }
}
```


### 8.4 Redis Usage

**Purpose**: Fast cache and temporary data storage

**Use Cases:**
1. **API Response Cache**
   ```python
   Key: "api:gifts:trending"
   TTL: 5 minutes
   Value: JSON response
   ```

2. **AI Insights Cache**
   ```python
   Key: "ai:insight:{gift_id}:{type}"
   TTL: 15 minutes
   Value: LLM analysis JSON
   ```

3. **User Session Data**
   ```python
   Key: "session:{telegram_id}"
   TTL: 24 hours
   Value: User context, last queries
   ```

4. **Rate Limiting**
   ```python
   Key: "ratelimit:{user_id}:{endpoint}"
   TTL: 1 minute
   Value: Request count
   ```

5. **Worker Coordination**
   ```python
   Key: "worker:lock:{worker_name}"
   TTL: 5 minutes
   Value: "locked" (prevents duplicate runs)
   ```

**Redis Data Structures:**
- **String**: Simple cache entries
- **Hash**: User sessions with multiple fields
- **Sorted Set**: Leaderboards (top gainers)
- **List**: Recent alerts queue

**Backup Strategy:**
- Redis is cache only, not source of truth
- All persistent data in PostgreSQL
- Redis can be flushed without data loss
- RDB snapshots for faster restarts


## 9. API Structure

### 9.1 REST API Endpoints

**Base URL**: `/api/v1`

#### Gifts Endpoints

**GET /gifts**
- Query: `?search=term&collection=name&min_price=1&max_price=100&sort=price&limit=20`
- Returns: Paginated list of gifts
- Cache: 5 minutes

**GET /gifts/{gift_id}**
- Returns: Full gift details with current market data
- Cache: 2 minutes

**GET /gifts/{gift_id}/price-history**
- Query: `?days=7&interval=1h`
- Returns: Time-series price data
- Cache: 15 minutes

**GET /gifts/{gift_id}/analysis**
- Returns: AI-powered trend analysis
- Cache: 15 minutes (Redis)

**GET /gifts/trending**
- Query: `?period=24h&limit=10`
- Returns: Top gaining/losing gifts
- Cache: 10 minutes

#### Collections Endpoints

**GET /collections**
- Returns: List of all collections with stats
- Cache: 1 hour

**GET /collections/{collection_id}**
- Returns: Collection details and floor price
- Cache: 5 minutes

**GET /collections/{collection_id}/stats**
- Returns: Volume, sales, health index
- Cache: 15 minutes

**GET /collections/trending**
- Returns: Trending collections by volume/price
- Cache: 10 minutes

#### Analytics Endpoints

**GET /analytics/market-overview**
- Returns: Global market stats (total volume, top movers)
- Cache: 5 minutes

**GET /analytics/signals**
- Query: `?signal_type=buy&min_confidence=70`
- Returns: Buy/sell/watch signals
- Cache: 10 minutes

**GET /analytics/best-deals**
- Returns: Undervalued gifts based on rarity
- Cache: 15 minutes

#### User Endpoints (Authenticated)

**GET /users/me**
- Returns: Current user profile
- Auth: Required

**GET /users/me/watchlist**
- Returns: User's watchlist with current prices
- Auth: Required

**POST /users/me/watchlist**
- Body: `{"gift_id": 123}`
- Action: Add gift to watchlist
- Auth: Required

**DELETE /users/me/watchlist/{gift_id}**
- Action: Remove from watchlist
- Auth: Required

**GET /users/me/alerts**
- Returns: Active and triggered alerts
- Auth: Required

**POST /users/me/alerts**
- Body: `{"gift_id": 123, "alert_type": "PRICE_BELOW", "threshold": 1.5}`
- Action: Create price alert
- Auth: Required

**DELETE /users/me/alerts/{alert_id}**
- Action: Delete alert
- Auth: Required


### 9.2 Authentication & Authorization

**Strategy**: JWT tokens for web, Telegram ID validation for bot

**Web Dashboard Authentication:**
```python
# POST /auth/login
# Body: {"telegram_id": 123456789, "auth_date": ..., "hash": ...}
# Uses Telegram Login Widget validation
# Returns: JWT token

# Header for authenticated requests:
# Authorization: Bearer <jwt_token>
```

**Bot Authentication:**
```python
# Automatically authenticated via Telegram
# User identified by telegram_id from message context
# No separate login required
```

**Rate Limiting:**
- Anonymous: 10 requests/minute
- Authenticated: 100 requests/minute
- Premium users: 500 requests/minute

### 9.3 Response Format

**Success Response:**
```json
{
  "status": "success",
  "data": { ... },
  "meta": {
    "timestamp": "2026-07-14T12:00:00Z",
    "cached": false
  }
}
```

**Error Response:**
```json
{
  "status": "error",
  "error": {
    "code": "GIFT_NOT_FOUND",
    "message": "Gift with ID 123 not found",
    "details": {}
  }
}
```

**Pagination Format:**
```json
{
  "status": "success",
  "data": [...],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "has_next": true
  }
}
```

### 9.4 API Versioning

**Strategy**: URL path versioning (`/api/v1`, `/api/v2`)

**Why path versioning?**
- Clear and explicit
- Easy to route at load balancer level
- Client can pin to specific version
- No header management needed

**Deprecation Policy:**
- Announce 60 days before deprecation
- Maintain old version for 90 days after new release
- Return `X-API-Deprecated: true` header


## 10. MVP Roadmap

### 10.1 MVP Scope (Phase 1 - 4 weeks)

**Core Features:**
1. ✅ **Data Collection**
   - Gift Asset API integration
   - Price tracking (5-minute intervals)
   - Basic collection metadata

2. ✅ **Database**
   - PostgreSQL + TimescaleDB setup
   - Core tables (gifts, collections, gift_prices)
   - Basic indexes

3. ✅ **REST API**
   - GET /gifts (list, search)
   - GET /gifts/{id} (details)
   - GET /gifts/{id}/price-history
   - GET /collections

4. ✅ **Telegram Bot**
   - /start - Welcome message
   - /search {query} - Find gifts
   - /price {gift_name} - Get current price
   - /trending - Top 10 trending gifts

5. ✅ **Basic Analytics**
   - 7d/30d price change calculation
   - Simple trend detection (up/down/stable)
   - Volume tracking

6. ✅ **AI Integration (Limited)**
   - Trend analysis for individual gifts
   - Simple prompts only
   - 15-minute cache

**MVP Success Criteria:**
- 100+ collections tracked
- <30s price update latency
- Bot responds in <3 seconds
- API handles 100 requests/minute
- 90% uptime


### 10.2 Phase 2 - Enhanced Features (Weeks 5-8)

**Additional Features:**
1. ✅ **User Management**
   - User registration
   - Watchlist (add/remove gifts)
   - User preferences

2. ✅ **Price Alerts**
   - Create alerts (price above/below)
   - Alert notifications via bot
   - Alert history

3. ✅ **Advanced Analytics**
   - Anomaly detection (flash crash, pumps)
   - Health index calculation
   - Buy/sell signals

4. ✅ **Web Dashboard (Basic)**
   - Gift list page
   - Gift detail page
   - Price charts
   - Search functionality

5. ✅ **Enhanced AI**
   - Risk assessment
   - Collection comparison
   - Natural language queries

**Phase 2 Goals:**
- 500+ active users
- 10,000+ API requests/day
- 80%+ cache hit rate
- <$10/month AI costs

### 10.3 Future Features (Phase 3+)

**Not in MVP, but planned:**

1. **Portfolio Tracking**
   - Connect Telegram wallet
   - Track owned gifts
   - Portfolio value over time
   - P&L calculations

2. **Advanced Alerts**
   - Volume spike alerts
   - Whale movement tracking
   - Collection floor changes
   - New listings

3. **Social Features**
   - Public watchlists
   - User leaderboards
   - Gift reviews/ratings
   - Community signals

4. **Advanced AI**
   - Multi-gift portfolio analysis
   - Correlation analysis
   - Predictive modeling
   - Sentiment analysis from Telegram channels

5. **Trading Integration**
   - Direct links to marketplaces
   - Quick buy buttons
   - Price comparison across platforms
   - Transaction history import

6. **Mobile App**
   - Native iOS/Android apps
   - Push notifications
   - Widgets for watchlists

7. **Premium Features**
   - Real-time alerts (<1 minute)
   - Advanced analytics
   - Custom AI queries
   - API access

8. **Gamification**
   - Achievement system
   - Prediction challenges
   - Rewards for accuracy


### 10.4 Technical Debt & Considerations

**MVP Trade-offs:**

1. **No Historical Backfill**
   - Start tracking from day 1, no historical data import
   - Justification: Simplifies MVP, data accumulates naturally
   - Future: Backfill via Gift Asset API historical endpoints

2. **Simple Authentication**
   - Telegram ID only, no email/password
   - Justification: Target audience already uses Telegram
   - Future: Add OAuth for web-only users

3. **Single-Instance Workers**
   - No distributed worker system initially
   - Justification: Sufficient for MVP scale
   - Future: Add Celery/RQ for horizontal scaling

4. **Basic Error Handling**
   - Retry logic exists but minimal monitoring
   - Justification: Focus on core functionality first
   - Future: Add Sentry, comprehensive logging

5. **No A/B Testing**
   - Single AI prompt per analysis type
   - Justification: Optimize costs before experimentation
   - Future: A/B test prompts for better insights

6. **Limited Caching Strategy**
   - Redis only, no CDN
   - Justification: Small user base initially
   - Future: Add CloudFlare or Fastly for static assets

7. **No Multi-Region Deployment**
   - Single region initially
   - Justification: User base concentrated in specific regions
   - Future: Multi-region for global users

**Performance Targets:**
- MVP: Handle 100 concurrent users
- Phase 2: Handle 1,000 concurrent users
- Phase 3: Handle 10,000+ concurrent users

**Scalability Plan:**
- Vertical scaling first (upgrade instance size)
- Add read replicas for database
- Implement connection pooling
- Add load balancer when needed
- Horizontal scaling for workers


## 11. Deployment Architecture

### 11.1 Docker Compose Setup

**Services:**
```yaml
services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    environment:
      POSTGRES_DB: giftscoutai
      POSTGRES_USER: giftscout
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"

  api:
    build: .
    command: uvicorn app.main:app --host 0.0.0.0 --port 8000
    environment:
      DATABASE_URL: postgresql+asyncpg://giftscout:${DB_PASSWORD}@postgres:5432/giftscoutai
      REDIS_URL: redis://redis:6379/0
      OPENROUTER_API_KEY: ${OPENROUTER_API_KEY}
      GIFTASSET_API_KEY: ${GIFTASSET_API_KEY}
    depends_on:
      - postgres
      - redis
    ports:
      - "8000:8000"

  bot:
    build: .
    command: python -m app.bot.main
    environment:
      DATABASE_URL: postgresql+asyncpg://giftscout:${DB_PASSWORD}@postgres:5432/giftscoutai
      REDIS_URL: redis://redis:6379/0
      TELEGRAM_BOT_TOKEN: ${TELEGRAM_BOT_TOKEN}
      OPENROUTER_API_KEY: ${OPENROUTER_API_KEY}
    depends_on:
      - postgres
      - redis
      - api

  workers:
    build: .
    command: python -m app.workers.scheduler
    environment:
      DATABASE_URL: postgresql+asyncpg://giftscout:${DB_PASSWORD}@postgres:5432/giftscoutai
      REDIS_URL: redis://redis:6379/0
      GIFTASSET_API_KEY: ${GIFTASSET_API_KEY}
    depends_on:
      - postgres
      - redis
```

### 11.2 Environment Variables

**.env file structure:**
```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/giftscoutai
DB_POOL_SIZE=20
DB_MAX_OVERFLOW=10

# Redis
REDIS_URL=redis://localhost:6379/0
REDIS_CACHE_TTL=900  # 15 minutes

# External APIs
GIFTASSET_API_KEY=your_api_key_here
GIFTASSET_BASE_URL=https://giftasset.gifts/api/v1
OPENROUTER_API_KEY=your_openrouter_key

# Telegram Bot
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_WEBHOOK_URL=https://yourdomain.com/bot/webhook

# AI Configuration
AI_MODEL=deepseek/deepseek-chat
AI_TEMPERATURE=0.3
AI_MAX_TOKENS=500
AI_CACHE_TTL=900

# Application
APP_ENV=production  # development, staging, production
LOG_LEVEL=INFO
SECRET_KEY=your_secret_key_for_jwt
```

### 11.3 Monitoring & Logging

**Logging Strategy:**
```python
# Structured JSON logging
{
  "timestamp": "2026-07-14T12:00:00Z",
  "level": "INFO",
  "service": "api",
  "endpoint": "/api/v1/gifts",
  "duration_ms": 45,
  "status_code": 200,
  "user_id": 123456
}
```

**Metrics to Track:**
- Request rate (per endpoint)
- Response time (p50, p95, p99)
- Error rate (4xx, 5xx)
- Database query time
- Cache hit rate
- Worker execution time
- AI API costs

**Health Check Endpoints:**
- `/health` - Overall system health
- `/health/db` - Database connection
- `/health/redis` - Redis connection
- `/health/workers` - Worker status


## 12. Key Architectural Decisions

### 12.1 Decision Log

**1. Why TimescaleDB over standard PostgreSQL?**
- **Decision**: Use TimescaleDB extension
- **Rationale**: 
  - Prices are time-series data with high insert volume
  - Native support for time-bucketing queries
  - Automatic compression saves 90%+ storage
  - Continuous aggregates improve query performance
  - Still 100% PostgreSQL compatible
- **Trade-off**: Slightly more complex setup vs standard PG

**2. Why FastAPI over Flask/Django?**
- **Decision**: FastAPI for REST API
- **Rationale**:
  - Native async support (critical for IO-bound operations)
  - Automatic OpenAPI docs
  - Type hints + Pydantic validation
  - High performance (similar to Node.js)
  - Modern Python (3.11+)
- **Trade-off**: Less mature ecosystem vs Flask

**3. Why Redis for caching vs Memcached?**
- **Decision**: Redis
- **Rationale**:
  - Richer data structures (lists, sorted sets)
  - Persistence option (RDB snapshots)
  - Pub/sub for future real-time features
  - Better Python client libraries
  - Rate limiting built-in
- **Trade-off**: Slightly higher memory usage

**4. Why OpenRouter vs direct OpenAI API?**
- **Decision**: OpenRouter as LLM gateway
- **Rationale**:
  - Access to multiple models (DeepSeek, GPT-4, Claude)
  - Cost optimization (can switch to cheaper models)
  - Fallback options if one provider is down
  - Single API key management
  - Usage tracking built-in
- **Trade-off**: Extra abstraction layer

**5. Why aiogram 3.x vs python-telegram-bot?**
- **Decision**: aiogram 3.x
- **Rationale**:
  - Native async/await support
  - Modern architecture with middleware
  - Better performance for high-volume bots
  - Active development
  - Type hints throughout
- **Trade-off**: Smaller community vs PTB

**6. Why separate workers vs background_tasks?**
- **Decision**: Separate worker processes with APScheduler
- **Rationale**:
  - Independent from web server restarts
  - Can scale workers separately
  - Better monitoring and logging
  - Scheduled jobs persist across deploys
  - Easier to debug
- **Trade-off**: More processes to manage

**7. Why JWT for web auth vs sessions?**
- **Decision**: JWT tokens
- **Rationale**:
  - Stateless (no server-side session storage)
  - Works well with React SPA
  - Can include user claims (premium status)
  - Scales horizontally easily
  - Standard approach for APIs
- **Trade-off**: Cannot revoke without blacklist


### 12.2 Data Consistency Strategy

**Problem**: Multiple workers updating same data simultaneously

**Solution**: Row-level locking + timestamps
```sql
-- Update with optimistic locking
UPDATE gifts 
SET current_floor_price = $1, updated_at = NOW()
WHERE id = $2 AND updated_at < NOW() - INTERVAL '1 minute';
-- Only update if not updated in last minute
```

**Worker Coordination:**
```python
# Redis lock to prevent duplicate runs
with redis_lock(f"worker:{worker_name}", timeout=300):
    run_worker()
```

### 12.3 Error Handling Philosophy

**Strategy**: Fail gracefully, log everything, retry intelligently

**Categories:**
1. **Retriable Errors** (Network, timeout)
   - Retry with exponential backoff
   - Max 3 attempts
   - Log after final failure

2. **Non-Retriable Errors** (Invalid data, auth)
   - Log immediately
   - Alert on critical errors
   - Skip and continue

3. **Partial Failures**
   - Process what succeeded
   - Log failed items
   - Resume from checkpoint

**Example:**
```python
async def fetch_gift_data(gift_id: int) -> Optional[Dict]:
    for attempt in range(3):
        try:
            return await api_client.get_gift(gift_id)
        except NetworkError:
            if attempt == 2:
                logger.error(f"Failed to fetch gift {gift_id} after 3 attempts")
                return None
            await asyncio.sleep(2 ** attempt)  # 1s, 2s, 4s
        except ValidationError as e:
            logger.error(f"Invalid data for gift {gift_id}: {e}")
            return None  # Don't retry validation errors
```

### 12.4 Security Considerations

**Input Validation:**
- All API inputs validated with Pydantic
- SQL injection prevented by parameterized queries
- XSS prevention in bot responses

**Rate Limiting:**
- Per-user limits (100 req/min authenticated)
- Per-IP limits (10 req/min anonymous)
- Worker API calls throttled

**Secrets Management:**
- Environment variables only
- Never commit .env to git
- Rotate API keys quarterly

**Bot Security:**
- Validate Telegram webhook signature
- Rate limit bot commands
- Sanitize user input before DB queries


## 13. Cost Estimation

### 13.1 Infrastructure Costs (Monthly, MVP)

**Hosting (DigitalOcean/Hetzner):**
- VPS (4 vCPU, 8GB RAM): $24/month
- Database storage (50GB): $5/month
- Backups: $5/month
- **Subtotal**: ~$34/month

**External Services:**
- Gift Asset API: Free tier or ~$10/month
- OpenRouter/DeepSeek: 
  - ~50,000 requests/month
  - $0.0002 per request
  - ~$10/month
- Redis Cloud (if not self-hosted): Free tier
- **Subtotal**: ~$20/month

**Total MVP Cost**: ~$54/month

### 13.2 Scaling Costs (1,000 active users)

**Infrastructure:**
- VPS upgrade (8 vCPU, 16GB RAM): $48/month
- Database (100GB): $10/month
- CDN (CloudFlare): Free tier
- **Subtotal**: ~$58/month

**External APIs:**
- Gift Asset API: $30/month (higher tier)
- AI costs: 
  - ~500,000 requests/month
  - Cache hit rate 80%
  - Actual AI calls: 100,000
  - Cost: $20/month
- **Subtotal**: ~$50/month

**Total at Scale**: ~$108/month

### 13.3 Cost Optimization Strategies

1. **AI Cache Aggressively**
   - Target 80%+ cache hit rate
   - Save ~$80/month at 1,000 users

2. **Use DeepSeek over GPT-4**
   - 10x cheaper than GPT-4
   - Similar quality for analytical tasks

3. **Implement Query Caching**
   - Cache popular queries in Redis
   - Reduce database load

4. **Batch API Requests**
   - Group Gift Asset API calls
   - Reduce number of requests

5. **TimescaleDB Compression**
   - Save 90% on storage costs
   - Built-in feature


## 14. Summary & Next Steps

### 14.1 Architecture Highlights

✅ **Scalable Foundation**
- TimescaleDB for efficient time-series storage
- Redis caching reduces database load
- Background workers separate concerns
- Async Python for high concurrency

✅ **Cost-Effective AI**
- Backend pre-computes metrics
- LLM interprets, not calculates
- Aggressive caching strategy
- DeepSeek for cost optimization

✅ **Reliable Data Pipeline**
- Multiple sync frequencies based on importance
- Duplicate detection
- Error handling with retries
- Worker monitoring

✅ **Production-Ready Design**
- Docker Compose deployment
- Health checks
- Structured logging
- Rate limiting

### 14.2 Implementation Priority

**Week 1-2: Foundation**
1. Set up PostgreSQL + TimescaleDB
2. Create core tables (gifts, collections, gift_prices)
3. Implement Gift Asset API client
4. Build basic data collection workers

**Week 3-4: API & Bot**
1. FastAPI setup with core endpoints
2. Telegram bot with basic commands
3. Simple analytics (price changes)
4. Redis caching layer

**Week 5-6: AI Integration**
1. OpenRouter client
2. Trend analysis prompts
3. AI response validation
4. Cache strategy for AI insights

**Week 7-8: Polish & Deploy**
1. User management
2. Watchlists and alerts
3. Monitoring setup
4. Production deployment
5. Testing and optimization

### 14.3 Success Metrics

**Technical:**
- API response time <500ms (p95)
- Worker runs complete <30s
- Cache hit rate >80%
- Database queries <100ms (p95)
- 99% uptime

**Business:**
- 100+ active users in month 1
- 1,000+ API requests/day
- <5% error rate
- 50+ watchlists created
- 100+ alerts configured

### 14.4 Risk Mitigation

**Risk: Gift Asset API rate limits**
- Mitigation: Implement request throttling, cache aggressively

**Risk: AI costs spiral out of control**
- Mitigation: Set hard caps, monitor per-user costs, implement quotas

**Risk: Database performance degrades**
- Mitigation: TimescaleDB compression, proper indexing, query optimization

**Risk: Worker failures cause data gaps**
- Mitigation: Health monitoring, automatic restarts, alerting

**Risk: Bot gets overwhelmed**
- Mitigation: Rate limiting, queue system, async processing

---

## Appendix A: Useful Queries

**Get 7-day price trend:**
```sql
SELECT 
    g.telegram_gift_name,
    FIRST(gp.floor_price, gp.time) as price_7d_ago,
    LAST(gp.floor_price, gp.time) as current_price,
    (LAST(gp.floor_price, gp.time) - FIRST(gp.floor_price, gp.time)) / 
        FIRST(gp.floor_price, gp.time) * 100 as change_pct
FROM gift_prices gp
JOIN gifts g ON gp.gift_id = g.id
WHERE gp.time > NOW() - INTERVAL '7 days'
GROUP BY g.telegram_gift_name;
```

**Find volume spikes:**
```sql
SELECT 
    c.name,
    gp.volume_24h,
    AVG(gp.volume_24h) OVER (
        PARTITION BY gp.collection_id 
        ORDER BY gp.time 
        ROWS BETWEEN 7 PRECEDING AND CURRENT ROW
    ) as avg_volume_7d,
    gp.volume_24h / NULLIF(AVG(gp.volume_24h) OVER (...), 0) as volume_ratio
FROM gift_prices gp
JOIN collections c ON gp.collection_id = c.id
WHERE gp.time > NOW() - INTERVAL '1 day'
  AND gp.volume_24h > AVG(...) * 3
ORDER BY volume_ratio DESC;
```

---

**Document Version**: 1.0  
**Last Updated**: July 14, 2026  
**Author**: GiftScoutAI Architecture Team  
**Status**: Ready for Implementation
