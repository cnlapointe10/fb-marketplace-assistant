import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.listing import GenerateListingResponse, ListingRead, ListingUpdate
from app.services.listing_service import ListingService

router = APIRouter(tags=["listings"])


@router.get("/items/{item_id}/listing", response_model=ListingRead)
async def get_listing(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ListingRead:
    service = ListingService(db)
    return await service.get_or_404(item_id)


@router.put("/items/{item_id}/listing", response_model=ListingRead)
async def update_listing(
    item_id: uuid.UUID,
    listing_in: ListingUpdate,
    db: AsyncSession = Depends(get_db),
) -> ListingRead:
    service = ListingService(db)
    return await service.update(item_id, listing_in, user_edited=True)


@router.post("/items/{item_id}/listing/regenerate", response_model=GenerateListingResponse)
async def regenerate_listing(
    item_id: uuid.UUID,
    force: bool = Query(False, description="Discard user edits and regenerate"),
    db: AsyncSession = Depends(get_db),
) -> GenerateListingResponse:
    service = ListingService(db)
    existing = await service.get_by_item_id(item_id)

    if existing and existing.user_edited and not force:
        raise HTTPException(
            409,
            "This listing has been manually edited. "
            "Pass ?force=true to regenerate and discard your changes.",
        )

    from app.tasks.item_tasks import generate_listing_task

    task = generate_listing_task.delay(str(item_id))
    return GenerateListingResponse(task_id=task.id)
