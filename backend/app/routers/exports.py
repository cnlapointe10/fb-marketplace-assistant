import math
import uuid
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.export import ExportBatchStatus
from app.schemas.export import ExportBatchCreate, ExportBatchRead, ExportTaskResponse
from app.schemas.item import PaginatedResponse
from app.services.export_service import ExportService

router = APIRouter(prefix="/exports", tags=["exports"])


@router.post("/", response_model=ExportTaskResponse, status_code=201)
async def create_export_batch(
    export_in: ExportBatchCreate,
    db: AsyncSession = Depends(get_db),
) -> ExportTaskResponse:
    service = ExportService(db)
    batch = await service.create_batch(export_in.listing_ids)

    from app.tasks.export_tasks import generate_export_task

    task = generate_export_task.delay(str(batch.id))
    return ExportTaskResponse(batch_id=batch.id, task_id=task.id)


@router.get("/", response_model=PaginatedResponse[ExportBatchRead])
async def list_export_batches(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[ExportBatchRead]:
    service = ExportService(db)
    batches, total = await service.list_batches(page, page_size)
    return PaginatedResponse(
        items=batches,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, math.ceil(total / page_size)),
    )


@router.get("/{batch_id}", response_model=ExportBatchRead)
async def get_export_batch(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ExportBatchRead:
    service = ExportService(db)
    return await service.get_or_404(batch_id)


@router.get("/{batch_id}/download")
async def download_export(
    batch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> FileResponse:
    service = ExportService(db)
    batch = await service.get_or_404(batch_id)

    if batch.status != ExportBatchStatus.completed:
        raise HTTPException(400, f"Export not ready (status: {batch.status.value})")

    export_path = Path(batch.export_path)
    if not export_path.exists():
        raise HTTPException(404, "Export file not found on disk")

    return FileResponse(
        path=str(export_path),
        filename=f"marketplace_export_{batch.id}.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
