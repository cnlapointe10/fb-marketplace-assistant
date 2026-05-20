# Deployment Guide (Proxmox Homelab)

## Production Deployment

### 1. Security checklist

- [ ] Change `POSTGRES_PASSWORD` from default
- [ ] Set a strong `SECRET_KEY` (64+ random chars)
- [ ] Set `DEBUG=false`
- [ ] Restrict `FRONTEND_URL` to your actual domain/IP
- [ ] Do not expose PostgreSQL or Redis ports to the internet
- [ ] Consider putting Nginx in front for TLS termination

### 2. Environment

```bash
cp .env.example .env
# Set all production values
```

### 3. Build and start

```bash
docker compose up -d --build
docker compose exec backend alembic upgrade head
```

### 4. Health check

```bash
curl http://localhost:8000/health
docker compose ps
```

## Persistence

All data is stored in:
- PostgreSQL named volume `postgres_data` (database)
- Redis named volume `redis_data` (task results)
- `./storage/` bind mount (uploaded files + exports)

**Back up all three.**

## Backup

```bash
bash scripts/backup.sh
```

Saves timestamped SQL dump + storage archive to `./backups/`.

Automate with cron:
```
0 3 * * * cd /opt/fb-marketplace-assistant && bash scripts/backup.sh >> /var/log/marketplace-backup.log 2>&1
```

## Updating

```bash
git pull
docker compose build
docker compose up -d
docker compose exec backend alembic upgrade head
```

## Logs

```bash
docker compose logs -f backend    # API logs
docker compose logs -f worker     # Celery task logs
docker compose logs -f frontend   # Next.js logs
```

## Resource Recommendations

For a typical homelab setup:
- PostgreSQL: 512MB RAM, 10GB disk
- Redis: 256MB RAM
- Backend + Worker: 1GB RAM combined
- Frontend: 256MB RAM
- Storage: Scale with your item library (photos + exports)
