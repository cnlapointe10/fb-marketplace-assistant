#!/usr/bin/env bash
set -euo pipefail

echo "▶ Waiting for database to be ready..."
until docker compose exec -T db pg_isready -U "${POSTGRES_USER:-marketplace}" -d "${POSTGRES_DB:-marketplace}" >/dev/null 2>&1; do
  sleep 1
done
echo "  Database is ready."

echo "▶ Running Alembic migrations..."
docker compose exec -T backend alembic upgrade head
echo "  Migrations complete."

echo "▶ Copying FB template to storage..."
docker compose exec -T backend sh -c "
  mkdir -p /storage/templates &&
  cp /storage/templates/fb_marketplace_template.xlsx /storage/templates/fb_marketplace_template.xlsx 2>/dev/null || true
"

echo "✓ Database initialized."
