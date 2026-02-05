# DocuFlow AI

> Intelligent document automation platform - Generate Word documents from Excel data at scale.

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14+-black.svg)](https://nextjs.org)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

## 🚀 Features

- **Excel Ingestion** - Parse .xlsx/.xls files with up to 1,000 rows
- **Word Template Processing** - Preserve formatting, fonts, images, and styles
- **AI-Powered Mapping** - Intelligent column-to-placeholder matching with OpenAI
- **Two-Phase Validation** - Structural + semantic validation with detailed error reporting
- **Bulk Generation** - Generate hundreds of documents in parallel
- **Dark Theme Dashboard** - Modern, intuitive step-by-step interface

## 📋 Prerequisites

- Docker & Docker Compose
- Python 3.11+
- Node.js 20+
- pnpm (recommended) or npm

## 🛠️ Quick Start

### 1. Clone the repository

```bash
git clone https://github.com/aimran6775/DocGen.git
cd DocGen
```

### 2. Set up environment variables

```bash
cp .env.example .env
# Edit .env with your configuration
```

### 3. Start with Docker

```bash
# Development mode
make dev

# Or manually
docker-compose up -d
```

### 4. Access the application

- **Frontend**: http://localhost:3000
- **API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## 🏗️ Project Structure

```
DocGen/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Config, security, logging
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   ├── services/       # Business logic
│   │   └── utils/          # Helpers
│   ├── alembic/            # Database migrations
│   └── tests/              # Backend tests
├── frontend/               # Next.js frontend
│   ├── app/                # App router pages
│   ├── components/         # React components
│   ├── lib/                # Utilities
│   └── styles/             # CSS/Tailwind
├── workers/                # Celery workers
│   └── tasks/              # Async tasks
├── infrastructure/         # Docker & deployment
│   ├── docker/             # Dockerfiles
│   └── nginx/              # Nginx config
├── shared/                 # Shared utilities
└── docs/                   # Documentation
```

## 🔧 Development

### Backend

```bash
cd backend
poetry install
poetry run uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
pnpm install
pnpm dev
```

### Running Tests

```bash
# Backend tests
cd backend && poetry run pytest

# Frontend tests
cd frontend && pnpm test
```

## 📚 API Documentation

Once running, visit:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 🔑 Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://...` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379` |
| `OPENAI_API_KEY` | OpenAI API key for AI features | - |
| `MAX_UPLOAD_SIZE` | Max file upload size in bytes | `52428800` |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost:3000` |

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.
