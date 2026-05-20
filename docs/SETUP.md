# Setup Guide

## Prerequisites

- Docker Engine 24+ and Docker Compose v2
- Git
- Python 3.x (for the template generator script — not required if skipped)

## First-Time Setup

### 1. Clone and configure

```bash
git clone <repo-url> fb-marketplace-assistant
cd fb-marketplace-assistant
cp .env.example .env
```

Edit `.env`:
- Set `POSTGRES_PASSWORD` to something secure
- Set `OLLAMA_BASE_URL` to your Ollama machine's IP (e.g. `http://192.168.1.50:11434`)
- Set `OLLAMA_MODEL` to a vision-capable model installed on your Ollama instance

### 2. Generate the spreadsheet template

```bash
python scripts/generate_template.py
```

This creates `templates/fb_marketplace_template.xlsx`.

If you have the real Facebook Marketplace bulk upload template, copy it here instead:
```bash
cp ~/Downloads/facebook_catalog_template.xlsx templates/fb_marketplace_template.xlsx
```

The exporter auto-detects the header row and works with either.

### 3. Build and start services

```bash
docker compose up -d --build
```

This starts: PostgreSQL, Redis, backend API, Celery worker, and the Next.js frontend.

### 4. Run database migrations

```bash
docker compose exec backend alembic upgrade head
```

Or use the helper script:
```bash
bash scripts/init_db.sh
```

### 5. Verify everything is running

```bash
docker compose ps          # all services should show "Up"
curl http://localhost:8000/health  # should return {"status":"ok"}
```

Open http://localhost:3000 in your browser.

## Environment Variables Reference

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_PASSWORD` | `changeme` | Database password |
| `POSTGRES_DB` | `marketplace` | Database name |
| `REDIS_URL` | `redis://redis:6379/0` | Redis connection |
| `AI_PROVIDER` | `ollama` | `ollama` or `openai` |
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Your Ollama server URL |
| `OLLAMA_MODEL` | `llava` | Vision model for item identification |
| `OLLAMA_TEXT_MODEL` | `mistral` | Text model for listing generation |
| `OPENAI_API_KEY` | (empty) | Only if `AI_PROVIDER=openai` |
| `EBAY_APP_ID` | (empty) | eBay Browse API credentials (optional) |
| `STORAGE_ROOT` | `/storage` | Internal storage path |
| `FB_TEMPLATE_PATH` | `/storage/templates/fb_marketplace_template.xlsx` | Template file path |
| `EXPORT_COLUMN_MAP` | (JSON) | Maps listing fields to template column names |
| `FRONTEND_URL` | `http://localhost:3000` | For CORS |

## Ollama Model Setup

On your GPU machine, install and pull models:

```bash
# Install Ollama: https://ollama.com
ollama pull llava          # vision (item identification)
ollama pull mistral        # text (listing generation, pricing)

# Verify Ollama is accessible from your Docker host:
curl http://192.168.1.50:11434/api/tags
```

Make sure port 11434 is accessible from your homelab network.
