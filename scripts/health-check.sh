#!/bin/bash
# DocuFlow AI - Health Check Script
# Usage: ./scripts/health-check.sh

set -e

echo "🏥 DocuFlow AI Health Check"
echo "=========================="
echo ""

# Check Docker
echo "🐳 Docker Status:"
if docker info > /dev/null 2>&1; then
    echo "   ✅ Docker is running"
else
    echo "   ❌ Docker is not running"
    exit 1
fi

# Check containers
echo ""
echo "📦 Container Status:"
docker-compose ps

# Backend health
echo ""
echo "🔧 Backend Health:"
BACKEND_HEALTH=$(curl -s http://localhost:8000/health 2>/dev/null || echo '{"status":"unreachable"}')
echo "   $BACKEND_HEALTH"

# Frontend health  
echo ""
echo "🌐 Frontend Health:"
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000 2>/dev/null || echo "000")
if [ "$FRONTEND_STATUS" == "200" ]; then
    echo "   ✅ Frontend is responding (HTTP $FRONTEND_STATUS)"
else
    echo "   ⚠️ Frontend status: HTTP $FRONTEND_STATUS"
fi

# PostgreSQL health
echo ""
echo "🗄️ PostgreSQL Health:"
PG_CONTAINER=$(docker-compose ps -q postgres 2>/dev/null)
if [ -n "$PG_CONTAINER" ]; then
    PG_STATUS=$(docker exec "$PG_CONTAINER" pg_isready -U docuflow 2>/dev/null || echo "not ready")
    echo "   $PG_STATUS"
else
    echo "   ⚠️ PostgreSQL container not found"
fi

# Redis health
echo ""
echo "📮 Redis Health:"
REDIS_CONTAINER=$(docker-compose ps -q redis 2>/dev/null)
if [ -n "$REDIS_CONTAINER" ]; then
    REDIS_PING=$(docker exec "$REDIS_CONTAINER" redis-cli ping 2>/dev/null || echo "not responding")
    echo "   Redis: $REDIS_PING"
else
    echo "   ⚠️ Redis container not found"
fi

# Celery worker health
echo ""
echo "👷 Celery Worker Health:"
CELERY_CONTAINER=$(docker-compose ps -q celery_worker 2>/dev/null)
if [ -n "$CELERY_CONTAINER" ]; then
    CELERY_STATUS=$(docker exec "$CELERY_CONTAINER" celery -A app.worker.celery_app inspect ping 2>/dev/null | head -5 || echo "not responding")
    echo "   $CELERY_STATUS"
else
    echo "   ⚠️ Celery worker container not found"
fi

# Disk usage
echo ""
echo "💾 Disk Usage:"
df -h . | tail -1

# Memory usage
echo ""
echo "🧠 Container Memory Usage:"
docker stats --no-stream --format "table {{.Name}}\t{{.MemUsage}}\t{{.CPUPerc}}" 2>/dev/null | head -10

echo ""
echo "=========================="
echo "Health check complete!"
