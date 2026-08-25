"""Moderation and abuse-reporting business logic (reporting to start)."""

from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.errors import ConflictError, NotFoundError, PermissionError
from app.models.report import Report
from app.models.user import User
from app.repositories.report import ReportRepository
from app.repositories.review import ReviewRepository
from app.schemas.report import ReportCreate


def report_review(db: Session, reporter: User, review_id: int, data: ReportCreate) -> Report:
    """File a report against a review (once per reporter)."""

    review = ReviewRepository(db).get(review_id)
    if review is None:
        raise NotFoundError("No such review.")
    if review.reviewer_id == reporter.id:
        raise PermissionError("You cannot report your own review.")

    reports = ReportRepository(db)
    if reports.get_by_review_and_reporter(review_id, reporter.id) is not None:
        raise ConflictError("You have already reported this review.")

    report = Report(review_id=review_id, reporter_id=reporter.id, reason=data.reason)
    reports.add(report)
    db.commit()
    db.refresh(report)
    return report
