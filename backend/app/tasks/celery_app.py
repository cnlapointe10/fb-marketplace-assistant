from celery import Celery

from app.config import get_settings

settings = get_settings()

celery_app = Celery(
    "marketplace",
    broker=settings.redis_url,
    backend=settings.redis_url,
    include=[
        "app.tasks.item_tasks",
        "app.tasks.search_tasks",
        "app.tasks.export_tasks",
    ],
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_acks_late=True,
    worker_prefetch_multiplier=1,  # prevents task starvation on long-running AI tasks
    task_routes={
        "tasks.process_item_photos": {"queue": "default"},
        "tasks.run_ai_extraction": {"queue": "ai"},
        "tasks.run_comp_search": {"queue": "search"},
        "tasks.generate_export": {"queue": "default"},
    },
)
