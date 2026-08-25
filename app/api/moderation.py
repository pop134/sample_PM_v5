"""Moderation and abuse-reporting endpoints (reporting to start)."""

from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.report import ReportCreate, ReportRead
from app.services import moderation as moderation_service

router = APIRouter(tags=["moderation"])


@router.post(
    "/reviews/{review_id}/report",
    response_model=ReportRead,
    status_code=status.HTTP_201_CREATED,
)
def report_review(
    review_id: int,
    data: ReportCreate,
    user: User = Depends(current_user),
    db: Session = Depends(get_db),
) -> ReportRead:
    report = moderation_service.report_review(db, user, review_id, data)
    return ReportRead.model_validate(report)
