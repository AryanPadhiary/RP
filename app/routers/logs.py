from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/logs", tags=["logs"])


@router.get("", response_model=list[schemas.AccessLogPublic])
def list_access_logs(
    student_id: Optional[str] = Query(default=None),
    location_slug: Optional[str] = Query(default=None),
    from_ts: Optional[datetime] = Query(default=None, alias="from"),
    to_ts: Optional[datetime] = Query(default=None, alias="to"),
    db: Session = Depends(get_db),
):
    stmt = select(models.AccessLog).join(models.Location)
    if student_id:
        stmt = stmt.where(models.AccessLog.student_id == student_id)
    if location_slug:
        stmt = stmt.where(models.AccessLog.location_slug == location_slug)
    if from_ts:
        stmt = stmt.where(models.AccessLog.scanned_at >= from_ts)
    if to_ts:
        stmt = stmt.where(models.AccessLog.scanned_at <= to_ts)
    stmt = stmt.order_by(models.AccessLog.scanned_at.desc())

    logs = db.execute(stmt).scalars().all()
    results: list[schemas.AccessLogPublic] = []
    for log in logs:
        student_name = log.student.full_name if log.student else "Unknown"
        location_name = log.location.name if log.location else log.location_slug
        results.append(
            schemas.AccessLogPublic(
                id=log.id,
                student_id=log.student_id or "",
                student_name=student_name,
                location_slug=log.location_slug,
                location_name=location_name,
                status=log.status,
                reason=log.reason,
                scanned_at=log.scanned_at,
            )
        )
    return results
