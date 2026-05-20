"""
Item processing Celery tasks.

All async logic lives in _async functions called via asyncio.run().
Each task creates its own DB session — never reuse request sessions.
"""

import asyncio
import uuid

from celery import shared_task

from app.config import get_settings
from app.database import AsyncSessionLocal
from app.models.item import Item, ItemStatus
from app.models.listing import ConditionEnum
from app.services.ai import get_ai_provider
from app.services.listing_service import ListingService
from app.utils.storage import get_absolute_path


@shared_task(bind=True, name="tasks.process_item_photos", max_retries=3)
def process_item_photos_task(self, item_id: str) -> None:
    """Resize uploaded photos and save processed versions."""
    try:
        asyncio.run(_process_photos_async(item_id))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


@shared_task(bind=True, name="tasks.run_ai_extraction", max_retries=2)
def run_ai_extraction_task(self, item_id: str) -> None:
    """Run full AI pipeline: identify item, generate listing, analyze pricing."""
    try:
        asyncio.run(_run_extraction_async(item_id))
    except Exception as exc:
        asyncio.run(_set_item_status_async(item_id, ItemStatus.pending))
        raise self.retry(exc=exc, countdown=120 * (self.request.retries + 1))


@shared_task(bind=True, name="tasks.generate_listing", max_retries=2)
def generate_listing_task(self, item_id: str) -> None:
    """Generate or regenerate a listing for an item."""
    try:
        asyncio.run(_generate_listing_async(item_id))
    except Exception as exc:
        raise self.retry(exc=exc, countdown=60)


async def _process_photos_async(item_id: str) -> None:
    from pathlib import Path

    try:
        from PIL import Image
    except ImportError:
        return

    settings = get_settings()
    processed_dir = Path(settings.storage_root) / "processed" / item_id
    processed_dir.mkdir(parents=True, exist_ok=True)

    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        from app.models.photo import Photo

        result = await db.execute(
            select(Photo).where(Photo.item_id == uuid.UUID(item_id))
        )
        photos = result.scalars().all()

        for photo in photos:
            if photo.processed_path:
                continue
            abs_path = get_absolute_path(photo.file_path, settings.storage_root)
            if not abs_path.exists():
                continue

            out_path = processed_dir / abs_path.name
            img = Image.open(abs_path)
            img.thumbnail((1200, 1200), Image.LANCZOS)
            img.save(out_path, optimize=True, quality=85)

            photo.processed_path = str(out_path.relative_to(settings.storage_root))

        await db.commit()


async def _run_extraction_async(item_id: str) -> None:
    settings = get_settings()
    provider = get_ai_provider()

    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        from sqlalchemy.orm import selectinload
        from app.models.photo import Photo

        result = await db.execute(
            select(Item)
            .options(selectinload(Item.photos))
            .where(Item.id == uuid.UUID(item_id))
        )
        item = result.scalar_one_or_none()
        if item is None:
            return

        item.status = ItemStatus.processing
        await db.commit()

        photo_paths = [
            str(get_absolute_path(p.processed_path or p.file_path, settings.storage_root))
            for p in item.photos
            if p.processed_path or p.file_path
        ]

        identification = await provider.identify_item(photo_paths, item.raw_description)

        item.extracted_title = identification.title
        item.extracted_brand = identification.brand
        item.extracted_model = identification.model
        item.extracted_condition = identification.condition
        item.estimated_category = identification.category
        item.ai_confidence = identification.confidence
        item.status = ItemStatus.analyzed
        await db.commit()

        await _generate_listing_async(item_id)


async def _generate_listing_async(item_id: str) -> None:
    provider = get_ai_provider()

    async with AsyncSessionLocal() as db:
        from sqlalchemy import select
        from app.models.analysis import DealAnalysis

        result = await db.execute(select(Item).where(Item.id == uuid.UUID(item_id)))
        item = result.scalar_one_or_none()
        if item is None:
            return

        analysis_result = await db.execute(
            select(DealAnalysis).where(DealAnalysis.item_id == item.id)
        )
        analysis = analysis_result.scalar_one_or_none()

        item_data = {
            "extracted_title": item.extracted_title,
            "extracted_brand": item.extracted_brand,
            "extracted_model": item.extracted_model,
            "extracted_condition": item.extracted_condition,
            "estimated_category": item.estimated_category,
        }
        analysis_data = (
            {
                "recommended_listing_price": str(analysis.recommended_listing_price)
                if analysis
                else None
            }
            if analysis
            else None
        )

        draft = await provider.generate_listing(item_data, analysis_data)

        condition_map = {
            "new": ConditionEnum.new,
            "like_new": ConditionEnum.like_new,
            "likenew": ConditionEnum.like_new,
            "good": ConditionEnum.good,
            "fair": ConditionEnum.fair,
            "poor": ConditionEnum.poor,
        }
        condition = condition_map.get(
            draft.condition.lower().replace(" ", "_"), ConditionEnum.good
        )

        listing_service = ListingService(db)
        await listing_service.create_or_replace(
            item.id,
            {
                "generated_title": draft.title[:80],
                "generated_description": draft.description,
                "generated_price": draft.price,
                "category": draft.category,
                "condition": condition,
                "tags": draft.tags,
                "shipping_notes": draft.shipping_notes,
                "pickup_notes": draft.pickup_notes,
                "user_edited": False,
            },
            preserve_if_user_edited=True,
        )

        item.status = ItemStatus.listed
        await db.commit()


async def _set_item_status_async(item_id: str, status: ItemStatus) -> None:
    async with AsyncSessionLocal() as db:
        from sqlalchemy import select

        result = await db.execute(select(Item).where(Item.id == uuid.UUID(item_id)))
        item = result.scalar_one_or_none()
        if item:
            item.status = status
            await db.commit()
