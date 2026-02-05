#!/bin/bash
# DocuFlow AI - Deployment Script
# Usage: ./scripts/deploy.sh [environment]

set -e

ENVIRONMENT=${1:-production}
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

echo "🚀 Deploying DocuFlow AI to ${ENVIRONMENT}..."

cd "$PROJECT_DIR"

# Load environment variables
if [ -f ".env.${ENVIRONMENT}" ]; then
    export $(cat ".env.${ENVIRONMENT}" | grep -v '^#' | xargs)
    echo "✅ Loaded environment from .env.${ENVIRONMENT}"
elif [ -f ".env" ]; then
    export $(cat ".env" | grep -v '^#' | xargs)
    echo "✅ Loaded environment from .env"
else
    echo "⚠️ No environment file found, using defaults"
fi

# Build images
echo "🔨 Building Docker images..."
if [ "$ENVIRONMENT" == "production" ]; then
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml build --no-cache
else
    docker-compose build
fi

# Run database migrations
echo "📦 Running database migrations..."
if [ "$ENVIRONMENT" == "production" ]; then
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml run --rm backend alembic upgrade head
else
    docker-compose run --rm backend alembic upgrade head
fi

# Start services
echo "🚀 Starting services..."
if [ "$ENVIRONMENT" == "production" ]; then
    docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d
else
    docker-compose up -d
fi

# Wait for services to be healthy
echo "⏳ Waiting for services to be healthy..."
sleep 10

# Health check
echo "🏥 Running health checks..."
BACKEND_HEALTH=$(curl -s http://localhost:8000/health || echo '{"status":"error"}')
echo "Backend: $BACKEND_HEALTH"

# Show status
echo ""
echo "📊 Service Status:"
docker-compose ps

echo ""
echo "✅ Deployment complete!"
echo ""
echo "🌐 Access the application:"
echo "   - Frontend: http://localhost:3000"
echo "   - API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
if [ "$ENVIRONMENT" == "production" ]; then
    echo "   - Flower (Celery): http://localhost:5555"
fi
