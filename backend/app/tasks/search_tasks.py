import asyncio
import uuid

from celery import shared_task

from app.database import AsyncSessionLocal


@shared_task(bind=True, name="tasks.run_comp_search", max_retries=3)
def run_comp_search_task(self, comp_search_id: str) -> None:
    try:
        asyncio.run(_run_comp_search_async(comp_search_id))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


async def _run_comp_search_async(comp_search_id: str) -> None:
    from sqlalchemy import select
    from app.models.comp import CompSearch
    from app.services.search_service import SearchService

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(CompSearch).where(CompSearch.id == uuid.UUID(comp_search_id))
        )
        comp_search = result.scalar_one_or_none()
        if comp_search is None:
            return

        service = SearchService(db)
        await service.run_comp_search(comp_search)
        await db.commit()
