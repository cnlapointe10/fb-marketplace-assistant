import uuid

from fastapi import HTTPException
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.item import Item, ItemStatus
from app.schemas.item import ItemCreate, ItemUpdate


class ItemService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create(self, item_in: ItemCreate) -> Item:
        item = Item(**item_in.model_dump())
        self.db.add(item)
        await self.db.flush()
        await self.db.refresh(item)
        return item

    async def get(self, item_id: uuid.UUID) -> Item:
        result = await self.db.execute(select(Item).where(Item.id == item_id))
        item = result.scalar_one_or_none()
        if item is None:
            raise HTTPException(404, f"Item {item_id} not found")
        return item

    async def get_detail(self, item_id: uuid.UUID) -> Item:
        result = await self.db.execute(
            select(Item)
            .options(
                selectinload(Item.photos),
                selectinload(Item.analysis),
                selectinload(Item.listing),
            )
            .where(Item.id == item_id)
        )
        item = result.scalar_one_or_none()
        if item is None:
            raise HTTPException(404, f"Item {item_id} not found")
        return item

    async def list(
        self,
        status: ItemStatus | None,
        page: int,
        page_size: int,
    ) -> tuple[list[Item], int]:
        q = select(Item).order_by(Item.created_at.desc())
        if status is not None:
            q = q.where(Item.status == status)

        count_q = select(func.count()).select_from(q.subquery())
        total: int = (await self.db.execute(count_q)).scalar_one()

        q = q.offset((page - 1) * page_size).limit(page_size)
        items = list((await self.db.execute(q)).scalars().all())
        return items, total

    async def update(self, item_id: uuid.UUID, item_in: ItemUpdate) -> Item:
        item = await self.get(item_id)
        for field, value in item_in.model_dump(exclude_unset=True).items():
            setattr(item, field, value)
        await self.db.flush()
        await self.db.refresh(item)
        return item

    async def delete(self, item_id: uuid.UUID) -> None:
        item = await self.get(item_id)
        await self.db.delete(item)
        await self.db.flush()

    async def set_status(self, item_id: uuid.UUID, status: ItemStatus) -> Item:
        item = await self.get(item_id)
        item.status = status
        await self.db.flush()
        return item
