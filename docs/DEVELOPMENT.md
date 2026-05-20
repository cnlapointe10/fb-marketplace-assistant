# Development Guide

## Running in Dev Mode

```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up
```

This enables:
- Backend hot reload (`uvicorn --reload`)
- Frontend hot reload (`next dev`)
- Source code mounted as volumes (no rebuild needed for code changes)
- Debug logging

## Backend Development

### Running tests

```bash
# Start a test database first (uses the main db container):
docker compose exec -T db psql -U marketplace -c "CREATE DATABASE marketplace_test" 2>/dev/null || true

# Run all tests
docker compose exec backend pytest

# Run specific test file
docker compose exec backend pytest tests/test_spreadsheet.py -v

# Run with coverage
docker compose exec backend pytest --cov=app tests/
```

### Adding a new database migration

```bash
# After modifying models:
docker compose exec backend alembic revision --autogenerate -m "add_new_column"

# Review the generated migration in backend/alembic/versions/
# Then apply:
docker compose exec backend alembic upgrade head
```

### Checking the API

Interactive docs available at http://localhost:8000/docs (Swagger UI) and
http://localhost:8000/redoc.

## Frontend Development

```bash
# Install deps locally (for IDE support):
cd frontend && npm install

# Type check:
npm run lint
```

## Celery Tasks

Monitor tasks via logs:
```bash
docker compose logs -f worker
```

Trigger a task manually (for testing):
```bash
docker compose exec backend python -c "
from app.tasks.item_tasks import run_ai_extraction_task
result = run_ai_extraction_task.delay('<item-uuid>')
print(result.id)
"
```

## Storage Layout

```
storage/
├── uploads/
│   └── {item-uuid}/
│       └── {uuid}.jpg       # original uploads
├── processed/
│   └── {item-uuid}/
│       └── {uuid}.jpg       # resized/optimized copies
├── exports/
│   └── fb_export_{ts}_{batch-id}.xlsx
└── templates/
    └── fb_marketplace_template.xlsx
```

Files are served at `/api/v1/files/{relative_path}`.

## Adding a New AI Provider

1. Create `backend/app/services/ai/my_provider.py`
2. Implement the `AIProvider` ABC from `base.py`
3. Add a case to `get_ai_provider()` in `backend/app/services/ai/__init__.py`
4. Add relevant env vars to `.env.example`
