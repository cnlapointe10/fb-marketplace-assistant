import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.analysis import DealAnalysis
from app.schemas.analysis import AnalysisTriggerResponse, DealAnalysisRead
from app.services.item_service import ItemService

router = APIRouter(tags=["analyses"])


@router.get("/items/{item_id}/analysis", response_model=DealAnalysisRead)
async def get_analysis(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> DealAnalysisRead:
    result = await db.execute(
        select(DealAnalysis).where(DealAnalysis.item_id == item_id)
    )
    analysis = result.scalar_one_or_none()
    if analysis is None:
        raise HTTPException(404, f"No analysis found for item {item_id}")
    return analysis


@router.post("/items/{item_id}/analyze", response_model=AnalysisTriggerResponse)
async def trigger_analysis(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> AnalysisTriggerResponse:
    item_service = ItemService(db)
    await item_service.get(item_id)  # 404 if not found

    from app.tasks.item_tasks import run_ai_extraction_task

    task = run_ai_extraction_task.delay(str(item_id))
    return AnalysisTriggerResponse(task_id=task.id)
