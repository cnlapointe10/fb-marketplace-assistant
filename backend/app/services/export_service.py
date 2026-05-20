import uuid
from datetime import datetime
from pathlib import Path

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.export import ExportBatch, ExportBatchStatus
from app.models.listing import ExportStatus, GeneratedListing
from app.utils.spreadsheet import build_export_bytes


class ExportService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.settings = get_settings()

    async def create_batch(self, listing_ids: list[uuid.UUID]) -> ExportBatch:
        listings = await self._fetch_listings(listing_ids)
        if not listings:
            raise HTTPException(400, "No valid listings found for export")

        batch = ExportBatch(
            status=ExportBatchStatus.pending,
            row_count=len(listings),
            template_used=self.settings.fb_template_path,
            export_path="",
        )
        self.db.add(batch)
        await self.db.flush()
        await self.db.refresh(batch)

        for listing in listings:
            listing.export_batch_id = batch.id
            listing.export_status = ExportStatus.queued

        await self.db.flush()
        return batch

    async def generate(self, batch_id: uuid.UUID) -> str:
        """Build and save the .xlsx file. Returns the absolute export path."""
        batch = await self.get_or_404(batch_id)
        listings = await self._get_batch_listings(batch_id)

        template_path = self.settings.fb_template_path
        if not Path(template_path).exists():
            raise FileNotFoundError(f"FB template not found at {template_path}")

        rows = [self._listing_to_row(l) for l in listings]

        try:
            xlsx_bytes = build_export_bytes(template_path, rows, self.settings.export_column_map)
        except ValueError as exc:
            batch.status = ExportBatchStatus.failed
            await self.db.flush()
            raise HTTPException(422, str(exc)) from exc

        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"fb_export_{timestamp}_{batch.id}.xlsx"
        exports_dir = Path(self.settings.storage_root) / "exports"
        exports_dir.mkdir(parents=True, exist_ok=True)
        export_path = exports_dir / filename
        export_path.write_bytes(xlsx_bytes)

        batch.export_path = str(export_path)
        batch.status = ExportBatchStatus.completed

        for listing in listings:
            listing.export_status = ExportStatus.exported

        await self.db.flush()
        return str(export_path)

    async def get_or_404(self, batch_id: uuid.UUID) -> ExportBatch:
        result = await self.db.execute(
            select(ExportBatch).where(ExportBatch.id == batch_id)
        )
        batch = result.scalar_one_or_none()
        if batch is None:
            raise HTTPException(404, f"Export batch {batch_id} not found")
        return batch

    async def list_batches(self, page: int, page_size: int) -> tuple[list[ExportBatch], int]:
        from sqlalchemy import func

        q = select(ExportBatch).order_by(ExportBatch.created_at.desc())
        total: int = (
            await self.db.execute(select(func.count()).select_from(q.subquery()))
        ).scalar_one()
        q = q.offset((page - 1) * page_size).limit(page_size)
        batches = list((await self.db.execute(q)).scalars().all())
        return batches, total

    async def _fetch_listings(self, listing_ids: list[uuid.UUID]) -> list[GeneratedListing]:
        result = await self.db.execute(
            select(GeneratedListing).where(GeneratedListing.id.in_(listing_ids))
        )
        return list(result.scalars().all())

    async def _get_batch_listings(self, batch_id: uuid.UUID) -> list[GeneratedListing]:
        result = await self.db.execute(
            select(GeneratedListing).where(GeneratedListing.export_batch_id == batch_id)
        )
        return list(result.scalars().all())

    @staticmethod
    def _listing_to_row(listing: GeneratedListing) -> dict:
        condition_display = listing.condition.value.replace("_", " ").title()
        return {
            "generated_title": listing.generated_title,
            "generated_price": float(listing.generated_price),
            "generated_description": listing.generated_description,
            "category": listing.category,
            "condition": condition_display,
        }
