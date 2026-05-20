import asyncio
import uuid

from celery import shared_task

from app.database import AsyncSessionLocal


@shared_task(bind=True, name="tasks.generate_export", max_retries=2)
def generate_export_task(self, batch_id: str) -> None:
    try:
        asyncio.run(_generate_export_async(batch_id))
    except Exception as exc:
        asyncio.run(_mark_failed_async(batch_id))
        raise self.retry(exc=exc, countdown=30)


async def _generate_export_async(batch_id: str) -> None:
    from app.services.export_service import ExportService

    async with AsyncSessionLocal() as db:
        service = ExportService(db)
        await service.generate(uuid.UUID(batch_id))
        await db.commit()


async def _mark_failed_async(batch_id: str) -> None:
    from sqlalchemy import select
    from app.models.export import ExportBatch, ExportBatchStatus

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(ExportBatch).where(ExportBatch.id == uuid.UUID(batch_id))
        )
        batch = result.scalar_one_or_none()
        if batch:
            batch.status = ExportBatchStatus.failed
            await db.commit()
