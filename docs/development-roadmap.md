# GiftScoutAI Development Roadmap
## Production-Ready Implementation Plan

**Version**: 1.0  
**Last Updated**: July 14, 2026  
**Status**: APPROVED - Ready for Development  
**Team Size**: 1-3 developers  
**Estimated Duration**: 8-10 weeks for MVP

---

## Overview

This roadmap provides a sequential, task-based implementation plan for GiftScoutAI. Each phase builds on the previous one, ensuring the application remains in a working state throughout development.

### Key Principles
- ✅ **Incremental development**: Small, testable commits
- ✅ **Continuous integration**: Each task produces working code
- ✅ **Low risk**: Critical path clearly marked
- ✅ **Production-ready**: Quality over speed
- ✅ **Testable**: Unit tests for business logic

### Technology Stack
- **Backend**: Python 3.11+, FastAPI, SQLAlchemy 2.x, Alembic
- **Database**: PostgreSQL 15+, TimescaleDB, Redis 7
- **Bot**: aiogram 3.x
- **AI**: OpenRouter, DeepSeek
- **Frontend**: React 18, TypeScript, Vite, TailwindCSS
- **Infrastructure**: Docker, Docker Compose

---


## Phase 0: Project Bootstrap (Week 1, Days 1-2)

**Goal**: Set up development environment and project structure  
**Duration**: 2 days  
**Complexity**: Low  
**Critical Path**: ✅ YES

### Task 0.1: Initialize Python Project
**Duration**: 1-2 hours  
**Complexity**: Low

**Deliverables**:
- Project directory structure
- Python virtual environment
- Dependencies management

**Files to Create**:
```
/
├── .gitignore
├── .env.example
├── README.md
├── requirements.txt
├── requirements-dev.txt
├── pyproject.toml
├── setup.py
└── app/
    └── __init__.py
```

**Dependencies**:
```txt
# requirements.txt
fastapi==0.104.1
uvicorn[standard]==0.24.0
sqlalchemy==2.0.23
alembic==1.12.1
asyncpg==0.29.0
psycopg2-binary==2.9.9
redis==5.0.1
aiogram==3.2.0
httpx==0.25.2
pydantic==2.5.0
pydantic-settings==2.1.0
python-jose[cryptography]==3.3.0
passlib[bcrypt]==1.7.4
python-multipart==0.0.6

# requirements-dev.txt
pytest==7.4.3
pytest-asyncio==0.21.1
pytest-cov==4.1.0
black==23.11.0
isort==5.12.0
flake8==6.1.0
mypy==1.7.1
```

**Acceptance Criteria**:
- [ ] Virtual environment activated
- [ ] All dependencies install without errors
- [ ] `python -m app` runs without ImportError

**Git Commit**: `init: bootstrap python project structure`

---

### Task 0.2: Configure Development Tools
**Duration**: 1 hour  
**Complexity**: Low

**Deliverables**:
- Code formatting configuration
- Linting rules
- Pre-commit hooks

**Files to Create**:
```
.editorconfig
.flake8
.pre-commit-config.yaml
pyproject.toml  # black, isort, mypy config
```

**pyproject.toml** (excerpt):
```toml
[tool.black]
line-length = 100
target-version = ['py311']

[tool.isort]
profile = "black"
line_length = 100

[tool.mypy]
python_version = "3.11"
strict = true
ignore_missing_imports = true
```

**Acceptance Criteria**:
- [ ] `black .` formats code
- [ ] `isort .` organizes imports
- [ ] `flake8` runs without errors
- [ ] `mypy app/` type checks pass

**Git Commit**: `chore: configure dev tools (black, isort, flake8, mypy)`

---

### Task 0.3: Environment Configuration
**Duration**: 1 hour  
**Complexity**: Low

**Deliverables**:
- Configuration management
- Environment variable loading
- Settings validation

**Files to Create**:
```
app/
├── config.py
└── core/
    ├── __init__.py
    └── settings.py
```

**app/core/settings.py**:
```python
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # App
    APP_NAME: str = "GiftScoutAI"
    APP_ENV: str = "development"
    DEBUG: bool = True
    
    # Database
    DATABASE_URL: str
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # External APIs
    GIFTASSET_API_KEY: str
    GIFTASSET_BASE_URL: str = "https://giftasset.gifts/api/v1"
    OPENROUTER_API_KEY: str
    
    # Telegram
    TELEGRAM_BOT_TOKEN: str
    
    # AI
    AI_MODEL: str = "deepseek/deepseek-chat"
    AI_TEMPERATURE: float = 0.3
    AI_MAX_TOKENS: int = 500
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

**Acceptance Criteria**:
- [ ] `.env.example` documented
- [ ] `Settings()` loads from .env
- [ ] Missing required vars raise error

**Git Commit**: `feat: add environment configuration with pydantic-settings`

---

### Task 0.4: Logging Setup
**Duration**: 1 hour  
**Complexity**: Low

**Deliverables**:
- Structured JSON logging
- Log levels configuration
- Request ID tracking

**Files to Create**:
```
app/core/
├── __init__.py
└── logging.py
```

**app/core/logging.py**:
```python
import logging
import sys
from typing import Any
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_obj = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }
        if hasattr(record, "extra"):
            log_obj.update(record.extra)
        return json.dumps(log_obj)

def setup_logging(level: str = "INFO"):
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(JSONFormatter())
    
    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    root_logger.addHandler(handler)
```

**Acceptance Criteria**:
- [ ] Logs output as JSON
- [ ] Log level configurable via env
- [ ] Works with asyncio

**Git Commit**: `feat: add structured JSON logging`

---


## Phase 1: Database Foundation (Week 1, Days 3-5)

**Goal**: Set up PostgreSQL, TimescaleDB, and database migrations  
**Duration**: 3 days  
**Complexity**: Medium  
**Critical Path**: ✅ YES

### Task 1.1: PostgreSQL + TimescaleDB Setup
**Duration**: Half day  
**Complexity**: Medium

**Deliverables**:
- PostgreSQL 15 installed
- TimescaleDB extension enabled
- Database created

**Files to Create**:
```
docker-compose.yml
scripts/
├── init-db.sh
└── check-db.sh
```

**docker-compose.yml**:
```yaml
version: '3.8'

services:
  postgres:
    image: timescale/timescaledb:latest-pg15
    environment:
      POSTGRES_DB: giftscoutai
      POSTGRES_USER: giftscout
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./scripts/init-db.sh:/docker-entrypoint-initdb.d/init.sh
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U giftscout"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

volumes:
  postgres_data:
  redis_data:
```

**Acceptance Criteria**:
- [ ] `docker-compose up -d` starts services
- [ ] psql connects successfully
- [ ] TimescaleDB extension available
- [ ] Redis responds to PING

**Git Commit**: `infra: add docker-compose with postgres and redis`

---

### Task 1.2: Alembic Migration Setup
**Duration**: 1-2 hours  
**Complexity**: Low

**Deliverables**:
- Alembic initialized
- Migration directory structure
- Database connection configured

**Files to Create**:
```
alembic.ini
alembic/
├── env.py
├── script.py.mako
└── versions/
    └── .gitkeep
app/database/
├── __init__.py
└── database.py
```

**app/database/database.py**:
```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.settings import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    pool_size=settings.DB_POOL_SIZE,
    max_overflow=settings.DB_MAX_OVERFLOW,
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

Base = declarative_base()

async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
```

**Acceptance Criteria**:
- [ ] `alembic init alembic` completes
- [ ] `alembic revision --autogenerate` works
- [ ] `alembic upgrade head` succeeds
- [ ] Database connection pool works

**Git Commit**: `feat: configure alembic for database migrations`

---

### Task 1.3: Core Tables Migration
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Deliverables**:
- SQLAlchemy models for core tables
- Initial migration created
- Tables created in database

**Files to Create**:
```
app/database/
├── models.py
└── __init__.py
alembic/versions/
└── 001_initial_schema.py
```

**app/database/models.py** (Core tables):
```python
from sqlalchemy import Column, Integer, String, Boolean, DECIMAL, BigInteger
from sqlalchemy import Text, ForeignKey, Index, TIMESTAMP, UniqueConstraint
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database.database import Base

class Collection(Base):
    __tablename__ = "collections"
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)
    short_name = Column(String(50))
    description = Column(Text)
    total_supply = Column(Integer)
    unique_owners = Column(Integer)
    floor_price = Column(DECIMAL(20, 8))
    market_cap = Column(DECIMAL(20, 8))
    volume_24h = Column(DECIMAL(20, 8))
    health_index = Column(DECIMAL(5, 2))
    is_premarket = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
    
    # Relationships
    gifts = relationship("Gift", back_populates="collection")

class Gift(Base):
    __tablename__ = "gifts"
    
    id = Column(Integer, primary_key=True)
    collection_id = Column(Integer, ForeignKey("collections.id", ondelete="CASCADE"))
    telegram_gift_id = Column(BigInteger, unique=True, nullable=False)
    telegram_gift_name = Column(String(100), unique=True, nullable=False)
    telegram_gift_number = Column(Integer)
    telegram_gift_title = Column(String(255))
    telegram_nft_url = Column(Text)
    
    # Media
    image_url = Column(Text)
    lottie_url = Column(Text)
    
    # Rarity
    rarity_tier = Column(String(50))
    rarity_score = Column(DECIMAL(10, 2))
    rarity_index = Column(DECIMAL(20, 10))
    
    # Market Data
    current_floor_price = Column(DECIMAL(20, 8))
    last_sale_price = Column(DECIMAL(20, 8))
    last_sale_time = Column(TIMESTAMP(timezone=True))
    
    # Metadata
    total_amount = Column(Integer)
    is_hidden = Column(Boolean, default=False)
    is_upgraded = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    
    created_at = Column(TIMESTAMP(timezone=True), server_default=func.now())
    updated_at = Column(TIMESTAMP(timezone=True), onupdate=func.now())
    
    # Relationships
    collection = relationship("Collection", back_populates="gifts")
    attributes = relationship("GiftAttribute", back_populates="gift")

class GiftAttribute(Base):
    __tablename__ = "gift_attributes"
    
    id = Column(Integer, primary_key=True)
    gift_id = Column(Integer, ForeignKey("gifts.id", ondelete="CASCADE"))
    attribute_type = Column(String(50), nullable=False)
    attribute_name = Column(String(100), nullable=False)
    rarity_percent = Column(DECIMAL(5, 2))
    media_url = Column(Text)
    
    __table_args__ = (
        UniqueConstraint('gift_id', 'attribute_type', 'attribute_name'),
    )
    
    # Relationships
    gift = relationship("Gift", back_populates="attributes")
```

**Acceptance Criteria**:
- [ ] `alembic revision --autogenerate -m "initial schema"` creates migration
- [ ] `alembic upgrade head` creates all tables
- [ ] Indexes created correctly
- [ ] Foreign keys enforced

**Git Commit**: `feat: add core database models (collections, gifts, attributes)`

---

### Task 1.4: TimescaleDB Hypertables
**Duration**: Half day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Deliverables**:
- gift_prices hypertable
- sales_history hypertable
- Continuous aggregates
- Retention policies

**Files to Create**:
```
alembic/versions/
└── 002_timescale_hypertables.py
app/database/models.py  # Add GiftPrice, SalesHistory
```

**Migration** (002_timescale_hypertables.py):
```python
"""create timescaledb hypertables

Revision ID: 002
Revises: 001
"""

def upgrade():
    # Create gift_prices table
    op.execute("""
        CREATE TABLE gift_prices (
            time TIMESTAMPTZ NOT NULL,
            gift_id INTEGER NOT NULL REFERENCES gifts(id) ON DELETE CASCADE,
            collection_id INTEGER NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
            price_getgems DECIMAL(20, 8),
            price_mrkt DECIMAL(20, 8),
            price_portals DECIMAL(20, 8),
            price_tonnel DECIMAL(20, 8),
            floor_price DECIMAL(20, 8),
            avg_price DECIMAL(20, 8),
            sales_count_24h INTEGER,
            volume_24h DECIMAL(20, 8),
            model_floor DECIMAL(20, 8),
            collection_floor DECIMAL(20, 8)
        );
    """)
    
    # Convert to hypertable
    op.execute("SELECT create_hypertable('gift_prices', 'time');")
    
    # Add indexes
    op.execute("CREATE INDEX idx_gift_prices_gift_time ON gift_prices(gift_id, time DESC);")
    op.execute("CREATE INDEX idx_gift_prices_collection_time ON gift_prices(collection_id, time DESC);")
    
    # Add retention policy (90 days)
    op.execute("SELECT add_retention_policy('gift_prices', INTERVAL '90 days');")
```

**Acceptance Criteria**:
- [ ] gift_prices is hypertable
- [ ] Indexes created
- [ ] Retention policy active
- [ ] Can insert time-series data

**Git Commit**: `feat: add timescaledb hypertables for price data`

---

### Task 1.5: User Tables Migration
**Duration**: 2 hours  
**Complexity**: Low

**Deliverables**:
- User, Watchlist, Alert models
- Migration created
- Tables in database

**Files to Create**:
```
alembic/versions/
└── 003_user_tables.py
app/database/models.py  # Add User, Watchlist, Alert
```

**Acceptance Criteria**:
- [ ] User table created
- [ ] Watchlists table with unique constraint
- [ ] Alerts table with indexes
- [ ] Foreign keys working

**Git Commit**: `feat: add user, watchlist, and alert tables`

---


## Phase 2: Core Domain Models (Week 2, Days 1-2)

**Goal**: Implement SQLAlchemy models and basic repository pattern  
**Duration**: 2 days  
**Complexity**: Medium  
**Critical Path**: ✅ YES

### Task 2.1: Complete SQLAlchemy Models
**Duration**: Half day  
**Complexity**: Low

**Deliverables**:
- All models with relationships
- Type hints on all fields
- Model methods for common operations

**Files to Update**:
```
app/database/models.py  # Complete all models
```

**Enhancements**:
```python
# Add to Gift model
class Gift(Base):
    # ... existing fields ...
    
    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.telegram_gift_name,
            "collection": self.collection.name if self.collection else None,
            "floor_price": float(self.current_floor_price) if self.current_floor_price else None,
            "rarity_tier": self.rarity_tier,
            "image_url": self.image_url,
        }
    
    @property
    def is_active(self) -> bool:
        return not self.is_hidden and not self.is_deleted
```

**Acceptance Criteria**:
- [ ] All models have __repr__
- [ ] to_dict() methods on main models
- [ ] Relationships load correctly
- [ ] Type hints complete

**Git Commit**: `feat: complete sqlalchemy models with helper methods`

---

### Task 2.2: Repository Pattern (Optional)
**Duration**: Half day  
**Complexity**: Medium  
**Optional**: ⚠️ Consider direct SQLAlchemy usage for MVP

**Deliverables**:
- Base repository class
- Gift repository
- Collection repository

**Files to Create**:
```
app/database/repositories/
├── __init__.py
├── base.py
├── gift_repository.py
└── collection_repository.py
```

**app/database/repositories/base.py**:
```python
from typing import Generic, TypeVar, Type, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database.database import Base

T = TypeVar("T", bound=Base)

class BaseRepository(Generic[T]):
    def __init__(self, model: Type[T], session: AsyncSession):
        self.model = model
        self.session = session
    
    async def get_by_id(self, id: int) -> Optional[T]:
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()
    
    async def get_all(self, skip: int = 0, limit: int = 100) -> List[T]:
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())
    
    async def create(self, **kwargs) -> T:
        instance = self.model(**kwargs)
        self.session.add(instance)
        await self.session.flush()
        await self.session.refresh(instance)
        return instance
```

**Note**: For MVP, consider using SQLAlchemy directly in services. Repository pattern adds abstraction that may not be necessary initially.

**Acceptance Criteria**:
- [ ] BaseRepository works with all models
- [ ] CRUD operations functional
- [ ] Async/await properly implemented

**Git Commit**: `feat: add repository pattern for database access`

---

### Task 2.3: Database Connection Pool Testing
**Duration**: 2 hours  
**Complexity**: Low  
**Critical Path**: ✅ YES

**Deliverables**:
- Connection pool stress test
- Query performance baseline
- Connection leak detection

**Files to Create**:
```
tests/
├── __init__.py
├── conftest.py
└── test_database.py
scripts/
└── benchmark-db.py
```

**tests/test_database.py**:
```python
import pytest
from app.database.database import get_db, engine

@pytest.mark.asyncio
async def test_db_connection():
    async for session in get_db():
        result = await session.execute("SELECT 1")
        assert result.scalar() == 1

@pytest.mark.asyncio
async def test_pool_size():
    # Test connection pool doesn't leak
    sessions = []
    for _ in range(25):  # More than pool size
        async for session in get_db():
            sessions.append(session)
    # Should complete without hanging
```

**Acceptance Criteria**:
- [ ] Connection pool handles 100 concurrent requests
- [ ] No connection leaks after 1000 requests
- [ ] Queries return in < 100ms

**Git Commit**: `test: add database connection pool tests`

---


## Phase 3: Gift Asset API Integration (Week 2, Days 3-5)

**Goal**: Implement Gift Asset API client with retry logic and rate limiting  
**Duration**: 3 days  
**Complexity**: Medium  
**Critical Path**: ✅ YES

### Task 3.1: HTTP Client Setup
**Duration**: 2 hours  
**Complexity**: Low

**Files to Create**:
```
app/services/market/
├── __init__.py
├── gift_asset_client.py
└── exceptions.py
```

**Key Features**:
- Async HTTP client (httpx)
- API key authentication
- Response parsing
- Custom exceptions

**Git Commit**: `feat: add gift asset api http client`

---

### Task 3.2: Retry Logic & Error Handling
**Duration**: Half day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Implementation**:
- Exponential backoff (3 retries)
- Network error handling
- API rate limit detection
- Timeout configuration

**Git Commit**: `feat: add retry logic with exponential backoff`

---

### Task 3.3: API Endpoints Implementation
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Endpoints to Implement**:
1. `get_gifts_price_list()` - Collection floor prices
2. `get_all_providers_sales_history()` - Recent sales
3. `get_collections_metadata()` - Collection info
4. `get_gifts_collections_emission()` - Supply stats
5. `get_gift_by_name()` - Individual gift details

**Git Commit**: `feat: implement all gift asset api endpoints`

---

### Task 3.4: Rate Limiting (Redis)
**Duration**: Half day  
**Complexity**: Medium

**Files to Create**:
```
app/core/
├── rate_limiter.py
└── redis.py
```

**Implementation**:
- Redis-based rate limiting
- Token bucket algorithm
- Per-endpoint limits

**Git Commit**: `feat: add redis-based rate limiting`

---

### Task 3.5: API Client Tests
**Duration**: Half day  
**Complexity**: Medium

**Files to Create**:
```
tests/services/
└── test_gift_asset_client.py
```

**Test Cases**:
- Successful API calls
- Retry on failure
- Rate limit handling
- Response parsing

**Git Commit**: `test: add gift asset api client tests`

---


## Phase 4: Data Collector Workers (Week 3)

**Goal**: Implement background workers for data synchronization  
**Duration**: 5 days  
**Complexity**: High  
**Critical Path**: ✅ YES

### Task 4.1: APScheduler Setup
**Duration**: Half day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/workers/
├── __init__.py
├── scheduler.py
└── base.py
```

**Features**:
- Async scheduler
- Job persistence
- Error handling
- Graceful shutdown

**Git Commit**: `feat: setup apscheduler for background workers`

---

### Task 4.2: Price Updater Worker
**Duration**: One day  
**Complexity**: High  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/workers/
└── price_updater.py
```

**Responsibilities**:
1. Fetch price list every 5 minutes
2. Parse and validate data
3. Insert into gift_prices (TimescaleDB)
4. Update gifts.current_floor_price
5. Invalidate Redis cache

**Logic Flow**:
```
1. Acquire Redis lock
2. Call Gift Asset API
3. Validate price data
4. Batch insert to gift_prices
5. Update current_floor_price
6. Release lock
7. Log metrics
```

**Git Commit**: `feat: implement price updater worker (5min interval)`

---

### Task 4.3: Sales Tracker Worker
**Duration**: One day  
**Complexity**: High  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/workers/
└── sales_tracker.py
```

**Responsibilities**:
1. Fetch sales history every 2 minutes
2. Deduplicate using unix_timestamp
3. Insert into sales_history
4. Trigger alert checks

**Deduplication Strategy**:
```python
# Check if sale already exists
existing = await session.execute(
    select(SalesHistory).where(
        SalesHistory.unix_timestamp == sale_data["unix_timestamp"],
        SalesHistory.telegram_gift_id == sale_data["telegram_gift_id"]
    )
)
if existing.scalar_one_or_none():
    continue  # Skip duplicate
```

**Git Commit**: `feat: implement sales tracker worker (2min interval)`

---

### Task 4.4: Collection Sync Worker
**Duration**: Half day  
**Complexity**: Medium

**Files to Create**:
```
app/workers/
└── collection_sync.py
```

**Responsibilities**:
1. Run daily at 00:00 UTC
2. Fetch collection metadata
3. Upsert collections table
4. Update gift attributes

**Git Commit**: `feat: implement collection sync worker (daily)`

---

### Task 4.5: Worker Monitoring & Health Checks
**Duration**: One day  
**Complexity**: Medium

**Files to Create**:
```
app/workers/
├── monitoring.py
└── health.py
app/api/routes/
└── health.py
```

**Features**:
- Worker last run timestamps (Redis)
- Success/failure metrics
- Health check endpoint
- Alert on worker failure

**Endpoint**: `GET /health/workers`
```json
{
  "price_updater": {
    "status": "healthy",
    "last_run": "2026-07-14T12:00:00Z",
    "next_run": "2026-07-14T12:05:00Z",
    "last_duration_ms": 12453
  }
}
```

**Git Commit**: `feat: add worker monitoring and health checks`

---

### Task 4.6: Worker Error Handling & Recovery
**Duration**: Half day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Features**:
- Catch all exceptions
- Log to structured logger
- Store failed jobs in Redis
- Retry failed jobs

**Git Commit**: `feat: add worker error handling and recovery`

---


## Phase 5: Analytics Engine (Week 4)

**Goal**: Implement market analytics and trend detection  
**Duration**: 5 days  
**Complexity**: High  
**Critical Path**: ✅ YES

### Task 5.1: Price Trend Analysis Service
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/services/
├── analytics_service.py
└── analytics/
    ├── __init__.py
    └── trend_analyzer.py
```

**Metrics to Calculate**:
- 24h price change (%)
- 7d price change (%)
- 30d price change (%)
- Price volatility (stddev)

**Implementation**:
```python
async def calculate_price_trend(gift_id: int, days: int = 7) -> dict:
    query = """
    SELECT 
        FIRST(floor_price, time) as start_price,
        LAST(floor_price, time) as current_price,
        STDDEV(floor_price) as volatility
    FROM gift_prices
    WHERE gift_id = :gift_id 
      AND time > NOW() - INTERVAL ':days days'
    """
    # Return change_pct, volatility, trend_direction
```

**Git Commit**: `feat: implement price trend analysis service`

---

### Task 5.2: Volume Analysis Service
**Duration**: Half day  
**Complexity**: Medium

**Metrics**:
- 24h volume (TON)
- Volume vs 7d average
- Sales count
- Volume spike detection (3x+)

**Git Commit**: `feat: implement volume analysis service`

---

### Task 5.3: Rarity Scoring Algorithm
**Duration**: One day  
**Complexity**: Medium

**Formula**:
```
Rarity Score = base_score * (1 + scarcity) * attribute_premium
```

**Factors**:
- Base rarity from attributes
- Market scarcity (supply ratio)
- Premium attributes count

**Git Commit**: `feat: implement rarity scoring algorithm`

---

### Task 5.4: Anomaly Detection
**Duration**: One day  
**Complexity**: High

**Anomalies to Detect**:
- Flash crash (20%+ drop in 1h)
- Pump (50%+ increase in 6h)
- Volume spike (5x+ average)
- Floor manipulation

**Git Commit**: `feat: implement anomaly detection system`

---

### Task 5.5: Health Index Calculation
**Duration**: One day  
**Complexity**: Medium

**Components** (0-100 score):
- Liquidity (30%)
- Distribution (25%)
- Whale concentration (20%)
- Floor stability (15%)
- Market cap (10%)

**Git Commit**: `feat: implement collection health index`

---

### Task 5.6: Analytics Worker
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
app/workers/
└── analytics_processor.py
```

**Schedule**: Every 15 minutes

**Tasks**:
1. Calculate trends for all gifts
2. Detect anomalies
3. Update health indexes
4. Cache results in Redis

**Git Commit**: `feat: add analytics processor worker`

---


## Phase 6: REST API (Week 5)

**Goal**: Implement FastAPI endpoints for web dashboard  
**Duration**: 5 days  
**Complexity**: Medium  
**Critical Path**: ✅ YES

### Task 6.1: FastAPI Application Setup
**Duration**: Half day  
**Complexity**: Low  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/
├── main.py
└── api/
    ├── __init__.py
    ├── deps.py
    └── routes/
        └── __init__.py
```

**app/main.py**:
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import gifts, collections, analytics
from app.core.logging import setup_logging

app = FastAPI(
    title="GiftScoutAI API",
    version="1.0.0",
    docs_url="/api/docs",
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routers
app.include_router(gifts.router, prefix="/api/v1")
app.include_router(collections.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")

@app.on_event("startup")
async def startup():
    setup_logging()
    # Initialize connections

@app.get("/health")
async def health():
    return {"status": "healthy"}
```

**Git Commit**: `feat: setup fastapi application with cors`

---

### Task 6.2: Pydantic Schemas
**Duration**: Half day  
**Complexity**: Low  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/api/schemas/
├── __init__.py
├── gift.py
├── collection.py
├── analytics.py
└── common.py
```

**app/api/schemas/gift.py**:
```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class GiftResponse(BaseModel):
    id: int
    name: str
    collection: str
    current_price: Optional[float]
    price_change_24h: Optional[float]
    rarity_tier: Optional[str]
    image_url: Optional[str]
    
    class Config:
        from_attributes = True

class GiftDetailResponse(GiftResponse):
    telegram_gift_id: int
    lottie_url: Optional[str]
    rarity_score: Optional[float]
    volume_24h: Optional[float]
    sales_count_24h: Optional[int]
    attributes: list[dict]

class GiftListParams(BaseModel):
    search: Optional[str] = None
    collection: Optional[str] = None
    min_price: Optional[float] = Field(None, ge=0)
    max_price: Optional[float] = Field(None, ge=0)
    sort: str = Field("price", regex="^(price|name|rarity)$")
    order: str = Field("asc", regex="^(asc|desc)$")
    page: int = Field(1, ge=1)
    limit: int = Field(20, ge=1, le=100)
```

**Git Commit**: `feat: add pydantic schemas for api responses`

---

### Task 6.3: Gifts Endpoints
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/api/routes/
└── gifts.py
```

**Endpoints**:
```python
GET /api/v1/gifts                    # List with filters
GET /api/v1/gifts/{gift_id}         # Gift details
GET /api/v1/gifts/{gift_id}/price-history  # Time-series
GET /api/v1/gifts/trending           # Top gainers/losers
GET /api/v1/gifts/search             # Search by name
```

**Features**:
- Pagination
- Filtering (price, collection, rarity)
- Sorting
- Redis caching (5 min TTL)

**Git Commit**: `feat: implement gifts api endpoints`

---

### Task 6.4: Collections Endpoints
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
app/api/routes/
└── collections.py
```

**Endpoints**:
```python
GET /api/v1/collections              # List all
GET /api/v1/collections/{id}         # Details
GET /api/v1/collections/{id}/stats   # Volume, health
GET /api/v1/collections/trending     # By volume
```

**Git Commit**: `feat: implement collections api endpoints`

---

### Task 6.5: Analytics Endpoints
**Duration**: One day  
**Complexity**: Medium

**Files to Create**:
```
app/api/routes/
└── analytics.py
```

**Endpoints**:
```python
GET /api/v1/analytics/market-overview    # Global stats
GET /api/v1/analytics/signals            # Buy/sell signals
GET /api/v1/analytics/best-deals         # Undervalued gifts
GET /api/v1/analytics/anomalies          # Recent anomalies
```

**Git Commit**: `feat: implement analytics api endpoints`

---

### Task 6.6: Response Caching (Redis)
**Duration**: Half day  
**Complexity**: Medium

**Implementation**:
```python
from functools import wraps
from app.core.redis import redis_client

def cache_response(ttl: int = 300):
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            cache_key = f"api:{func.__name__}:{str(kwargs)}"
            cached = await redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            result = await func(*args, **kwargs)
            await redis_client.setex(cache_key, ttl, json.dumps(result))
            return result
        return wrapper
    return decorator
```

**Git Commit**: `feat: add redis caching for api responses`

---

### Task 6.7: API Rate Limiting
**Duration**: Half day  
**Complexity**: Low

**Implementation**:
- Rate limit middleware
- Per-IP limits (anonymous: 10/min)
- Per-user limits (authenticated: 100/min)
- 429 response on limit exceeded

**Git Commit**: `feat: add rate limiting middleware`

---

### Task 6.8: Error Handling & Validation
**Duration**: Half day  
**Complexity**: Low

**Features**:
- Global exception handler
- Validation error responses
- 404 for not found
- Structured error responses

**Git Commit**: `feat: add global error handling`

---


## Phase 7: Telegram Bot (Week 6)

**Goal**: Implement Telegram bot with basic commands  
**Duration**: 5 days  
**Complexity**: Medium  
**Critical Path**: ✅ YES

### Task 7.1: Aiogram Bot Setup
**Duration**: Half day  
**Complexity**: Low  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/bot/
├── __init__.py
├── main.py
├── handlers/
│   └── __init__.py
└── keyboards/
    └── __init__.py
```

**app/bot/main.py**:
```python
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.redis import RedisStorage
from app.core.settings import settings

bot = Bot(token=settings.TELEGRAM_BOT_TOKEN)
storage = RedisStorage.from_url(settings.REDIS_URL)
dp = Dispatcher(storage=storage)

async def main():
    # Register handlers
    from app.bot.handlers import start, search, price, trending
    dp.include_router(start.router)
    dp.include_router(search.router)
    dp.include_router(price.router)
    dp.include_router(trending.router)
    
    # Start polling
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
```

**Git Commit**: `feat: setup aiogram telegram bot`

---

### Task 7.2: Start Command Handler
**Duration**: 2 hours  
**Complexity**: Low

**Files to Create**:
```
app/bot/handlers/
└── start.py
```

**Commands**:
```python
/start - Welcome message + main menu
/help - Available commands
```

**Features**:
- User registration (upsert to users table)
- Welcome message with inline keyboard
- Command list

**Git Commit**: `feat: implement /start and /help commands`

---

### Task 7.3: Search Command Handler
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/bot/handlers/
└── search.py
```

**Command**: `/search {query}`

**Features**:
- Search gifts by name
- Fuzzy matching
- Display top 5 results
- Pagination with inline buttons
- Show price, rarity, collection

**Git Commit**: `feat: implement /search command with pagination`

---

### Task 7.4: Price Command Handler
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
app/bot/handlers/
└── price.py
```

**Command**: `/price {gift_name}`

**Features**:
- Display current floor price
- 24h/7d price change
- Volume stats
- Quick actions (Add to watchlist, Set alert)

**Git Commit**: `feat: implement /price command`

---

### Task 7.5: Trending Command Handler
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
app/bot/handlers/
└── trending.py
```

**Command**: `/trending`

**Features**:
- Top 10 gainers (24h)
- Top 10 losers (24h)
- Highest volume
- Toggle between categories

**Git Commit**: `feat: implement /trending command`

---

### Task 7.6: Inline Keyboards
**Duration**: One day  
**Complexity**: Medium

**Files to Create**:
```
app/bot/keyboards/
├── main_menu.py
├── gift_actions.py
└── pagination.py
```

**Keyboards**:
- Main menu (Search, Trending, My Watchlist, Settings)
- Gift actions (Add to Watchlist, Set Alert, Analysis)
- Pagination (Previous, Next, Page X/Y)

**Git Commit**: `feat: add inline keyboards for bot navigation`

---

### Task 7.7: Bot Middlewares
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
app/bot/middlewares/
├── __init__.py
├── auth.py
└── logging.py
```

**Middlewares**:
- User authentication (create/update user)
- Request logging
- Rate limiting
- Error handling

**Git Commit**: `feat: add bot middlewares (auth, logging, rate limit)`

---

### Task 7.8: Bot Error Handling
**Duration**: 2 hours  
**Complexity**: Low

**Features**:
- Global error handler
- User-friendly error messages
- Log errors to structured logger
- Notify admins on critical errors

**Git Commit**: `feat: add bot error handling`

---


## Phase 8: AI Analyst (Week 7)

**Goal**: Integrate OpenRouter AI for market insights  
**Duration**: 5 days  
**Complexity**: High  
**Critical Path**: ⚠️ PARTIAL (Basic trend analysis critical, advanced features optional)

### Task 8.1: OpenRouter Client
**Duration**: Half day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/services/ai/
├── __init__.py
├── client.py
└── exceptions.py
```

**Features**:
- Async HTTP client
- DeepSeek model selection
- Token management
- Error handling

**Git Commit**: `feat: implement openrouter ai client`

---

### Task 8.2: AI Prompts System
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/services/ai/
├── prompts.py
└── schemas.py
```

**Prompts**:
1. Trend Analysis
2. Risk Assessment
3. Gift Finder (NLP search)
4. Collection Comparison

**app/services/ai/schemas.py**:
```python
from pydantic import BaseModel, Field, validator
from typing import Literal, List

class TrendAnalysis(BaseModel):
    trend: Literal["up", "down", "stable"]
    risk_level: Literal["low", "medium", "high"]
    recommendation: Literal["buy", "hold", "sell"]
    confidence: int = Field(ge=0, le=100)
    reason: str = Field(min_length=20, max_length=200)
    key_factors: List[str] = Field(max_items=5)
```

**Git Commit**: `feat: implement ai prompts and response schemas`

---

### Task 8.3: Trend Analyzer
**Duration**: One day  
**Complexity**: High  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/services/ai/analyzers/
├── __init__.py
└── trend_analyzer.py
```

**Workflow**:
1. Fetch gift data + market metrics
2. Calculate all metrics (backend)
3. Prepare context for LLM
4. Call OpenRouter
5. Validate response
6. Cache in Redis (15 min)

**Git Commit**: `feat: implement ai trend analyzer`

---

### Task 8.4: AI Cache Strategy
**Duration**: Half day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Implementation**:
```python
async def get_ai_insight(gift_id: int, insight_type: str):
    cache_key = f"ai:insight:{gift_id}:{insight_type}"
    
    # Try cache first
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Generate new insight
    insight = await generate_insight(gift_id, insight_type)
    
    # Cache for 15 minutes
    await redis.setex(cache_key, 900, json.dumps(insight))
    return insight
```

**Git Commit**: `feat: implement ai insights caching (redis)`

---

### Task 8.5: Fallback Mechanism
**Duration**: Half day  
**Complexity**: Medium

**Features**:
- Rule-based analysis if AI fails
- Return stale cache if available
- Retry with exponential backoff

**Rule-Based Fallback**:
```python
def rule_based_trend(change_7d: float, volume_ratio: float) -> str:
    if change_7d > 15 and volume_ratio > 2:
        return "strong_uptrend"
    elif change_7d > 5:
        return "moderate_uptrend"
    elif change_7d < -5:
        return "downtrend"
    else:
        return "stable"
```

**Git Commit**: `feat: add fallback mechanism for ai failures`

---

### Task 8.6: AI Cost Monitoring
**Duration**: Half day  
**Complexity**: Low

**Features**:
- Track API calls per day
- Calculate cost (DeepSeek pricing)
- Alert on budget threshold
- Cache hit rate monitoring

**Git Commit**: `feat: add ai cost monitoring and alerts`

---

### Task 8.7: Bot AI Commands (Optional)
**Duration**: One day  
**Complexity**: Medium  
**Optional**: ⚠️ Can be postponed to Phase 10

**Commands**:
```
/analyze {gift_name} - AI trend analysis
/compare {gift1} {gift2} - Compare two gifts
/recommend {collection} - AI recommendations
```

**Git Commit**: `feat: add ai analysis bot commands`

---


## Phase 9: Frontend Dashboard (Week 8) - OPTIONAL FOR MVP

**Goal**: Build React dashboard for web access  
**Duration**: 5 days  
**Complexity**: High  
**Optional**: ⚠️ Can be postponed post-MVP

### Task 9.1: React Project Setup
**Duration**: Half day  
**Complexity**: Low

**Setup**:
```bash
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install axios react-router-dom @tanstack/react-query
npm install -D tailwindcss postcss autoprefixer
```

**Files to Create**:
```
frontend/
├── src/
│   ├── main.tsx
│   ├── App.tsx
│   ├── api/
│   ├── components/
│   ├── pages/
│   └── hooks/
├── tailwind.config.js
└── package.json
```

**Git Commit**: `feat: initialize react frontend with vite and tailwindcss`

---

### Task 9.2: API Client (Axios)
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
frontend/src/api/
├── client.ts
└── endpoints.ts
```

**Git Commit**: `feat: add axios api client with react-query`

---

### Task 9.3: Gift List Page
**Duration**: One day  
**Complexity**: Medium

**Features**:
- Gift cards grid
- Search bar
- Filters (collection, price range)
- Sorting
- Pagination

**Git Commit**: `feat: implement gift list page with filters`

---

### Task 9.4: Gift Detail Page
**Duration**: One day  
**Complexity**: Medium

**Features**:
- Gift information
- Price chart (7d/30d)
- Attributes
- AI analysis section
- Add to watchlist button

**Git Commit**: `feat: implement gift detail page with price chart`

---

### Task 9.5: Dashboard Home
**Duration**: One day  
**Complexity**: Medium

**Sections**:
- Market overview stats
- Trending gifts
- Recent alerts
- Top gainers/losers

**Git Commit**: `feat: implement dashboard home page`

---

### Task 9.6: Authentication (Telegram Login)
**Duration**: One day  
**Complexity**: High

**Features**:
- Telegram Login Widget
- JWT token management
- Protected routes
- User profile

**Git Commit**: `feat: add telegram login widget authentication`

---

**Note**: Frontend can be built in parallel or postponed to post-MVP. Focus on bot first.

---


## Phase 10: Notifications & Alerts (Week 9)

**Goal**: Implement user watchlists and price alerts  
**Duration**: 5 days  
**Complexity**: Medium  
**Critical Path**: ⚠️ PARTIAL (Watchlists critical, alerts can be simple)

### Task 10.1: Watchlist Service
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/services/
└── watchlist_service.py
```

**Features**:
- Add gift to watchlist
- Remove from watchlist
- Get user watchlist with current prices
- Max limit per user (100 items)

**Git Commit**: `feat: implement watchlist service`

---

### Task 10.2: Watchlist Bot Commands
**Duration**: One day  
**Complexity**: Medium  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/bot/handlers/
└── watchlist.py
```

**Commands**:
```
/watchlist - View watchlist
/add {gift_name} - Add to watchlist
/remove {gift_name} - Remove from watchlist
```

**Features**:
- Display watchlist with current prices
- Show price changes since added
- Pagination
- Quick actions (Remove, Set Alert)

**Git Commit**: `feat: implement watchlist bot commands`

---

### Task 10.3: Alert Service
**Duration**: One day  
**Complexity**: High

**Files to Create**:
```
app/services/
└── alert_service.py
```

**Alert Types**:
1. PRICE_BELOW - Notify when price drops below threshold
2. PRICE_ABOVE - Notify when price goes above threshold
3. VOLUME_SPIKE - Notify on unusual volume (optional)

**Git Commit**: `feat: implement alert service`

---

### Task 10.4: Alert Checker Worker
**Duration**: One day  
**Complexity**: High  
**Critical Path**: ✅ YES

**Files to Create**:
```
app/workers/
└── alert_checker.py
```

**Schedule**: Every 3 minutes

**Logic**:
```python
async def check_alerts():
    # Get active alerts
    active_alerts = await get_active_alerts()
    
    for alert in active_alerts:
        current_price = await get_current_price(alert.gift_id)
        
        if should_trigger(alert, current_price):
            await mark_alert_triggered(alert.id)
            await send_telegram_notification(alert.user_id, alert)
```

**Git Commit**: `feat: implement alert checker worker`

---

### Task 10.5: Alert Bot Commands
**Duration**: One day  
**Complexity**: Medium

**Files to Create**:
```
app/bot/handlers/
└── alerts.py
```

**Commands**:
```
/alerts - View active alerts
/alert {gift_name} {type} {value} - Create alert
/cancel_alert {id} - Cancel alert
```

**Examples**:
```
/alert LunarSnake-140643 below 1.5
/alert LunarSnake-140643 above 2.0
```

**Git Commit**: `feat: implement alert bot commands`

---

### Task 10.6: User API Endpoints
**Duration**: Half day  
**Complexity**: Low

**Files to Create**:
```
app/api/routes/
└── users.py
```

**Endpoints**:
```python
GET /api/v1/users/me                # Profile
GET /api/v1/users/me/watchlist      # Watchlist
POST /api/v1/users/me/watchlist     # Add to watchlist
DELETE /api/v1/users/me/watchlist/{gift_id}
GET /api/v1/users/me/alerts         # Alerts
POST /api/v1/users/me/alerts        # Create alert
DELETE /api/v1/users/me/alerts/{id}
```

**Git Commit**: `feat: add user api endpoints (watchlist, alerts)`

---

