#!/bin/sh
set -e
exec celery -A app.tasks.celery_app worker \
  --loglevel=info \
  --concurrency=4 \
  --queues=default,ai,search \
  "$@"
