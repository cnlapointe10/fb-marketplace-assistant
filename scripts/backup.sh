#!/usr/bin/env bash
set -euo pipefail

TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="./backups"
mkdir -p "$BACKUP_DIR"

echo "▶ Backing up database..."
docker compose exec -T db pg_dump \
  -U "${POSTGRES_USER:-marketplace}" \
  "${POSTGRES_DB:-marketplace}" \
  > "$BACKUP_DIR/db_${TIMESTAMP}.sql"
echo "  Saved: $BACKUP_DIR/db_${TIMESTAMP}.sql"

echo "▶ Backing up storage..."
tar -czf "$BACKUP_DIR/storage_${TIMESTAMP}.tar.gz" ./storage/
echo "  Saved: $BACKUP_DIR/storage_${TIMESTAMP}.tar.gz"

echo "✓ Backup complete: $TIMESTAMP"
