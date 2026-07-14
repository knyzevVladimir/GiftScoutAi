# GiftScoutAI

AI-powered analytical platform for Telegram Gifts NFT market.

## Overview

GiftScoutAI provides real-time market intelligence, trend detection, and trading signals through both a Telegram bot and web dashboard.

## Features

- 📊 Real-time price tracking across multiple marketplaces
- 🔍 Trend detection and market analysis
- 🤖 AI-powered insights using DeepSeek
- 💬 Telegram bot for instant notifications
- 📈 Web dashboard for comprehensive analytics
- ⚠️ Price alerts and watchlists
- 🎨 Rarity scoring and health index

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy 2.x
- PostgreSQL + TimescaleDB
- Redis
- aiogram 3.x

### AI & Analytics
- OpenRouter API
- DeepSeek models

### Frontend
- React 18
- TypeScript
- Vite
- TailwindCSS

### Infrastructure
- Docker
- Docker Compose

## Project Structure

```
GiftScoutAI/
├── backend/                 # Backend application
│   ├── app/
│   │   ├── api/            # REST API endpoints
│   │   ├── bot/            # Telegram bot
│   │   ├── core/           # Core utilities
│   │   ├── db/             # Database models & repos
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   ├── workers/        # Background workers
│   │   └── utils/          # Helper functions
│   └── pyproject.toml
├── frontend/                # Frontend application
├── docs/                    # Documentation
├── tests/                   # Test suite
├── docker-compose.yml
├── Makefile
└── pyproject.toml
```

## Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- uv package manager (recommended)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/giftscoutai.git
   cd giftscoutai
   ```

2. **Install dependencies**
   ```bash
   # Install uv (if not already installed)
   pip install uv
   
   # Install project dependencies
   uv sync
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

4. **Start services**
   ```bash
   # Start PostgreSQL, Redis, and application
   docker-compose up -d
   
   # Or use Makefile
   make up
   ```

5. **Run the application**
   ```bash
   # Development mode
   make dev
   
   # Or manually
   uv run uvicorn backend.app.main:app --reload
   ```

### Development

```bash
# Run tests
make test

# Format code
make format

# Run linters
make lint

# Run type checking
make type-check

# View logs
make logs
```

## Available Commands

Run `make help` to see all available commands.

```bash
make help          # Show all commands
make up            # Start Docker services
make down          # Stop Docker services
make dev           # Run development server
make test          # Run tests
make format        # Format code with black and isort
make lint          # Run linting
make type-check    # Run mypy
make clean         # Clean temporary files
```

## API Documentation

Once the application is running, access the API documentation:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- OpenAPI JSON: http://localhost:8000/openapi.json

## Configuration

See `.env.example` for all available configuration options.

### Required Environment Variables

- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `SECRET_KEY`: Application secret key
- `GIFTASSET_API_KEY`: Gift Asset API key
- `OPENROUTER_API_KEY`: OpenRouter API key
- `TELEGRAM_BOT_TOKEN`: Telegram bot token

## Architecture

For detailed architecture documentation, see [docs/giftscoutai-architecture.md](docs/giftscoutai-architecture.md).

For development roadmap, see [docs/development-roadmap.md](docs/development-roadmap.md).

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- [Gift Asset API](https://giftasset.gifts/) for market data
- [OpenRouter](https://openrouter.ai/) for AI model access
- [FastAPI](https://fastapi.tiangolo.com/) for the web framework
- [aiogram](https://aiogram.dev/) for Telegram bot framework
