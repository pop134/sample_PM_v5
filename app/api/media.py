"""Media endpoints (upload to start; fetch/list/delete follow)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.media import MediaRead
from app.services import media as media_service

router = APIRouter(prefix="/media", tags=["media"])


@router.post("", response_model=MediaRead, status_code=status.HTTP_201_CREATED)
async def upload_media(
    file: UploadFile = File(...),
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> MediaRead:
    data = await file.read()
    asset = media_service.save_upload(db, user, data, original_filename=file.filename)
    return MediaRead.model_validate(asset)
