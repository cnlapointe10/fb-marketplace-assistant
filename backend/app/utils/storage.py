import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile


async def save_upload(
    file: UploadFile,
    item_id: uuid.UUID,
    storage_root: str,
) -> tuple[str, int]:
    """
    Save an uploaded file to storage/uploads/{item_id}/.
    Returns (relative_path, file_size) where relative_path is relative to storage_root.
    """
    upload_dir = Path(storage_root) / "uploads" / str(item_id)
    upload_dir.mkdir(parents=True, exist_ok=True)

    ext = Path(file.filename or "upload").suffix.lower() or ".jpg"
    filename = f"{uuid.uuid4()}{ext}"
    dest = upload_dir / filename

    size = 0
    async with aiofiles.open(dest, "wb") as f:
        while chunk := await file.read(65536):
            await f.write(chunk)
            size += len(chunk)

    relative = str(dest.relative_to(storage_root))
    return relative, size


def get_absolute_path(relative_path: str, storage_root: str) -> Path:
    return Path(storage_root) / relative_path


def file_url(relative_path: str) -> str:
    """Convert a storage-relative path to the API file serving URL."""
    return f"/api/v1/files/{relative_path}"
