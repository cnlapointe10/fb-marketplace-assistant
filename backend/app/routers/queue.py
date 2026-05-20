import asyncio

from fastapi import APIRouter

router = APIRouter(prefix="/queue", tags=["queue"])


@router.get("/")
async def get_queue_status() -> dict:
    from app.tasks.celery_app import celery_app

    def _inspect():
        inspector = celery_app.control.inspect(timeout=0.5)
        active = inspector.active() or {}
        reserved = inspector.reserved() or {}
        return active, reserved

    active, reserved = await asyncio.to_thread(_inspect)

    return {
        "active_tasks": sum(len(v) for v in active.values()),
        "queued_tasks": sum(len(v) for v in reserved.values()),
        "workers": list(active.keys()),
    }
