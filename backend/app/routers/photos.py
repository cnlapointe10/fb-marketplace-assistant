import uuid

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.photo import PhotoRead
from app.services.item_service import ItemService
from app.services.photo_service import PhotoService

router = APIRouter(tags=["photos"])


@router.post("/items/{item_id}/photos", response_model=list[PhotoRead], status_code=201)
async def upload_photos(
    item_id: uuid.UUID,
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
) -> list[PhotoRead]:
    item_service = ItemService(db)
    await item_service.get(item_id)  # 404 if not found

    photo_service = PhotoService(db)
    photos = []
    for file in files:
        photo = await photo_service.save(item_id, file)
        photos.append(photo)
    return photos


@router.get("/items/{item_id}/photos", response_model=list[PhotoRead])
async def list_photos(
    item_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[PhotoRead]:
    photo_service = PhotoService(db)
    return await photo_service.list_for_item(item_id)


@router.delete("/photos/{photo_id}", status_code=204)
async def delete_photo(
    photo_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> None:
    photo_service = PhotoService(db)
    await photo_service.delete(photo_id)
