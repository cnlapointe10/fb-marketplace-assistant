# FB Marketplace Assistant

Self-hosted AI-assisted marketplace listing system for personal use. Runs in a Proxmox homelab via Docker Compose.

## What it does

1. **Deal Analysis** — Upload photos + description → AI identifies item, searches comps, generates pricing analysis
2. **Listing Generation** — Creates optimized FB Marketplace listings (title, description, price, condition)
3. **Spreadsheet Export** — Exports listings into the official FB Marketplace bulk upload template

## Quick Start

### 1. Configure environment

```bash
cp .env.example .env
# Edit .env — at minimum set POSTGRES_PASSWORD and OLLAMA_BASE_URL
```

### 2. Generate the FB template

```bash
pip install openpyxl  # or: python -m pip install openpyxl
python scripts/generate_template.py
```

### 3. Start all services

```bash
docker compose up -d
```

### 4. Run migrations

```bash
docker compose exec backend alembic upgrade head
```

### 5. Open the app

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API docs: http://localhost:8000/docs

## Stack

| Component | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Backend API | FastAPI, Python 3.11 |
| Database | PostgreSQL 15 |
| Queue/Cache | Redis 7 |
| Background Jobs | Celery 5 |
| AI (default) | Ollama (remote) |
| AI (optional) | OpenAI GPT-4o |
| Spreadsheet | openpyxl |

## AI Configuration

### Ollama (default — your homelab GPU machine)

```env
AI_PROVIDER=ollama
OLLAMA_BASE_URL=http://192.168.1.50:11434   # your GPU machine IP
OLLAMA_MODEL=llava                            # vision model
OLLAMA_TEXT_MODEL=mistral                     # text model
```

Recommended models:
- Vision: `llava`, `llava:13b`, `llama3.2-vision`
- Text: `mistral`, `llama3.1`, `qwen2.5`

### OpenAI (optional)

```env
AI_PROVIDER=openai
OPENAI_API_KEY=sk-...
```

## Spreadsheet Export

The exporter loads your FB Marketplace bulk upload template, auto-detects the
header row (preserving all rows above it exactly), and appends your listings below.

Copy the real FB Marketplace template to `templates/fb_marketplace_template.xlsx`
or use the generated sample template.

Column mapping is configurable via `EXPORT_COLUMN_MAP` env var (JSON).

## Development

See [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md).

## Deployment

See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md).

## Backup

```bash
bash scripts/backup.sh
```

Backups saved to `./backups/`.
