#!/bin/bash
# DocuFlow AI - Backup Script
# Usage: ./scripts/backup.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
BACKUP_DIR="${PROJECT_DIR}/backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)

echo "📦 Starting backup..."

# Create backup directory
mkdir -p "$BACKUP_DIR"

# Load environment variables
if [ -f "${PROJECT_DIR}/.env" ]; then
    export $(cat "${PROJECT_DIR}/.env" | grep -v '^#' | xargs)
fi

# Database backup
echo "🗄️ Backing up PostgreSQL database..."
POSTGRES_CONTAINER=$(docker-compose ps -q postgres)
if [ -n "$POSTGRES_CONTAINER" ]; then
    docker exec "$POSTGRES_CONTAINER" pg_dump -U "${POSTGRES_USER:-docuflow}" "${POSTGRES_DB:-docuflow}" | gzip > "${BACKUP_DIR}/db_${TIMESTAMP}.sql.gz"
    echo "✅ Database backup: ${BACKUP_DIR}/db_${TIMESTAMP}.sql.gz"
else
    echo "⚠️ PostgreSQL container not running, skipping database backup"
fi

# Upload files backup
echo "📁 Backing up uploaded files..."
if [ -d "${PROJECT_DIR}/uploads" ]; then
    tar -czf "${BACKUP_DIR}/uploads_${TIMESTAMP}.tar.gz" -C "$PROJECT_DIR" uploads
    echo "✅ Uploads backup: ${BACKUP_DIR}/uploads_${TIMESTAMP}.tar.gz"
else
    echo "⚠️ No uploads directory found"
fi

# Generated documents backup
echo "📄 Backing up generated documents..."
if [ -d "${PROJECT_DIR}/generated" ]; then
    tar -czf "${BACKUP_DIR}/generated_${TIMESTAMP}.tar.gz" -C "$PROJECT_DIR" generated
    echo "✅ Generated docs backup: ${BACKUP_DIR}/generated_${TIMESTAMP}.tar.gz"
else
    echo "⚠️ No generated directory found"
fi

# Cleanup old backups (keep last 7 days)
echo "🧹 Cleaning up old backups..."
find "$BACKUP_DIR" -name "*.gz" -mtime +7 -delete

echo ""
echo "✅ Backup complete!"
echo "📁 Backup location: $BACKUP_DIR"
ls -lh "$BACKUP_DIR"/*_${TIMESTAMP}* 2>/dev/null || echo "No files backed up"
