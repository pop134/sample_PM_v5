"""Media business logic (upload/save to start)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.errors import ValidationError
from app.core.images import detect_image_type
from app.core.storage import get_storage
from app.models.media import MediaAsset
from app.models.user import User
from app.repositories.media import MediaRepository


def save_upload(
    db: Session,
    owner: User,
    data: bytes,
    original_filename: str | None = None,
) -> MediaAsset:
    """Validate an uploaded image, persist its bytes and record the asset."""

    if not data:
        raise ValidationError("The uploaded file is empty.")

    settings = get_settings()
    if len(data) > settings.max_upload_bytes:
        raise ValidationError("The uploaded file is too large.")

    detected = detect_image_type(data)
    if detected is None:
        raise ValidationError("Only JPEG, PNG, GIF or WebP images are accepted.")
    content_type, extension = detected

    stored_path = get_storage().save(data, subdir=str(owner.id), extension=extension)
    asset = MediaAsset(
        owner_id=owner.id,
        stored_path=stored_path,
        original_filename=original_filename,
        content_type=content_type,
        byte_size=len(data),
    )
    MediaRepository(db).add(asset)
    db.commit()
    db.refresh(asset)
    return asset
