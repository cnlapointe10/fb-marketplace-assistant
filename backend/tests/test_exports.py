import uuid
from decimal import Decimal

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.export import ExportBatch, ExportBatchStatus
from app.models.item import Item, ItemStatus
from app.models.listing import ConditionEnum, ExportStatus, GeneratedListing


@pytest_asyncio = pytest.fixture  # alias for clarity


@pytest.fixture
async def item_with_listing(db_session: AsyncSession) -> Item:
    from app.models.item import Item

    item = Item(
        status=ItemStatus.listed,
        extracted_title="Test Item",
        estimated_category="Electronics",
    )
    db_session.add(item)
    await db_session.flush()

    listing = GeneratedListing(
        item_id=item.id,
        generated_title="Test Item for Sale",
        generated_description="Great item",
        generated_price=Decimal("49.99"),
        category="Electronics",
        condition=ConditionEnum.good,
        tags=[],
        export_status=ExportStatus.draft,
    )
    db_session.add(listing)
    await db_session.commit()
    await db_session.refresh(listing)
    return item, listing


@pytest.mark.asyncio
async def test_list_exports_empty(client: AsyncClient):
    r = await client.get("/api/v1/exports")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "total" in data


@pytest.mark.asyncio
async def test_create_export_invalid_listing_id(client: AsyncClient):
    r = await client.post(
        "/api/v1/exports",
        json={"listing_ids": ["00000000-0000-0000-0000-000000000000"]},
    )
    # Empty result set raises 400
    assert r.status_code in (400, 422)
