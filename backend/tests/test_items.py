import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_item_minimal(client: AsyncClient):
    r = await client.post("/api/v1/items", json={})
    assert r.status_code == 201
    data = r.json()
    assert data["status"] == "pending"
    assert "id" in data


@pytest.mark.asyncio
async def test_create_item_with_description(client: AsyncClient):
    r = await client.post("/api/v1/items", json={"raw_description": "iPhone 12 Pro, good condition"})
    assert r.status_code == 201
    assert r.json()["raw_description"] == "iPhone 12 Pro, good condition"


@pytest.mark.asyncio
async def test_list_items(client: AsyncClient):
    await client.post("/api/v1/items", json={})
    r = await client.get("/api/v1/items")
    assert r.status_code == 200
    data = r.json()
    assert "items" in data
    assert "total" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_list_items_status_filter(client: AsyncClient):
    r = await client.get("/api/v1/items?status=pending")
    assert r.status_code == 200
    data = r.json()
    assert all(i["status"] == "pending" for i in data["items"])


@pytest.mark.asyncio
async def test_get_item(client: AsyncClient):
    create_r = await client.post("/api/v1/items", json={})
    item_id = create_r.json()["id"]
    r = await client.get(f"/api/v1/items/{item_id}")
    assert r.status_code == 200
    assert r.json()["id"] == item_id
    assert "photos" in r.json()


@pytest.mark.asyncio
async def test_get_item_not_found(client: AsyncClient):
    r = await client.get("/api/v1/items/00000000-0000-0000-0000-000000000000")
    assert r.status_code == 404


@pytest.mark.asyncio
async def test_update_item(client: AsyncClient):
    create_r = await client.post("/api/v1/items", json={})
    item_id = create_r.json()["id"]
    r = await client.patch(
        f"/api/v1/items/{item_id}",
        json={"extracted_title": "Test Item", "extracted_brand": "TestBrand"},
    )
    assert r.status_code == 200
    assert r.json()["extracted_title"] == "Test Item"
    assert r.json()["extracted_brand"] == "TestBrand"


@pytest.mark.asyncio
async def test_delete_item(client: AsyncClient):
    create_r = await client.post("/api/v1/items", json={})
    item_id = create_r.json()["id"]
    r = await client.delete(f"/api/v1/items/{item_id}")
    assert r.status_code == 204
    r2 = await client.get(f"/api/v1/items/{item_id}")
    assert r2.status_code == 404


@pytest.mark.asyncio
async def test_health(client: AsyncClient):
    r = await client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
