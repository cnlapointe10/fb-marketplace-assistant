import math
import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.item import ItemStatus
from app.schemas.item import ItemCreate, ItemDetail, ItemRead, ItemUpdate, PaginatedResponse
from app.services.item_service import ItemService

router = APIRouter(prefix="/items", tags=["items"])


@router.post("/", response_model=ItemRead, status_code=201)
async def create_item(
    item_in: ItemCreate,
    db: AsyncSession = Depends(get_db),
) -> ItemRead:
    service = ItemService(db)
    item = await service.create(item_in)
    return item


@router.get("/", response_model=PaginatedResponse[ItemRead])
async def list_items(
    status: ItemStatus | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
) -> PaginatedResponse[ItemRead]:
    service = ItemService(db)
    items, total = await service.list(status, page, page_size)
    return PaginatedResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=max(1, math.ceil(total / page_size)),
    )


@router.get("/{item_id}", response_model=ItemDetail)
async def get_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> ItemDetail:
    service = ItemService(db)
    return await service.get_detail(item_id)


@router.patch("/{item_id}", response_model=ItemRead)
async def update_item(
    item_id: uuid.UUID,
    item_in: ItemUpdate,
    db: AsyncSession = Depends(get_db),
) -> ItemRead:
    service = ItemService(db)
    return await service.update(item_id, item_in)


@router.delete("/{item_id}", status_code=204)
async def delete_item(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    service = ItemService(db)
    await service.delete(item_id)
