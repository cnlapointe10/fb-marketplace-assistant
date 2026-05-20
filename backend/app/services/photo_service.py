import uuid

from fastapi import HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.models.photo import Photo
from app.utils.storage import save_upload, get_absolute_path

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/gif"}
MAX_FILE_SIZE = 20 * 1024 * 1024  # 20 MB


class PhotoService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.settings = get_settings()

    async def save(self, item_id: uuid.UUID, file: UploadFile) -> Photo:
        if file.content_type not in ALLOWED_CONTENT_TYPES:
            raise HTTPException(
                400, f"Unsupported file type: {file.content_type}. Use JPEG, PNG, or WebP."
            )

        relative_path, file_size = await save_upload(
            file, item_id, self.settings.storage_root
        )

        if file_size > MAX_FILE_SIZE:
            get_absolute_path(relative_path, self.settings.storage_root).unlink(missing_ok=True)
            raise HTTPException(413, "File exceeds 20 MB limit")

        photo = Photo(
            item_id=item_id,
            file_path=relative_path,
            original_filename=file.filename or "upload",
            file_size=file_size,
        )
        self.db.add(photo)
        await self.db.flush()
        await self.db.refresh(photo)
        return photo

    async def list_for_item(self, item_id: uuid.UUID) -> list[Photo]:
        result = await self.db.execute(
            select(Photo).where(Photo.item_id == item_id).order_by(Photo.created_at)
        )
        return list(result.scalars().all())

    async def delete(self, photo_id: uuid.UUID) -> None:
        result = await self.db.execute(select(Photo).where(Photo.id == photo_id))
        photo = result.scalar_one_or_none()
        if photo is None:
            raise HTTPException(404, f"Photo {photo_id} not found")

        for path in (photo.processed_path, photo.file_path):
            if path:
                abs_path = get_absolute_path(path, self.settings.storage_root)
                abs_path.unlink(missing_ok=True)

        await self.db.delete(photo)
        await self.db.flush()
