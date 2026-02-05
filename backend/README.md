# DocuFlow AI - Backend

FastAPI backend for the DocuFlow AI document automation platform.

## Features

- RESTful API with OpenAPI documentation
- Async PostgreSQL with SQLAlchemy 2.0
- Celery workers for background document generation
- OpenAI integration for intelligent mapping
- Excel and Word document processing

## Development

```bash
# Install dependencies
poetry install

# Run development server
poetry run uvicorn app.main:app --reload --port 8000

# Run tests
poetry run pytest

# Format code
poetry run black .
poetry run isort .
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
