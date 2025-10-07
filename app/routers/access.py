from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_scanner_slug
from ..security import InvalidTokenError, decode_token_safe

router = APIRouter(prefix="/access", tags=["access"])


@router.post("/verify")
def verify_scan(
    data: schemas.AccessLogCreate,
    scanner_slug: str = Depends(get_scanner_slug),
    db: Session = Depends(get_db),
):
    location_slug = data.location_slug or scanner_slug
    location = _get_location(db, location_slug)
    if not location:
        return _build_response(False, "Unknown location provided")

    try:
        token_payload = decode_token_safe(data.token)
    except InvalidTokenError as exc:
        _log_access(
            db=db,
            student_id=None,
            location=location,
            status_label="DENIED",
            reason="invalid_token",
        )
        db.flush()
        db.commit()
        return _build_response(False, f"Invalid QR token: {exc}")

    if token_payload.get("type") != "qr":
        return _fail_with_log(db, location, token_payload.get("sub"), "invalid_type", "Token is not a QR pass")

    student_id = token_payload.get("sub")
    nonce = token_payload.get("nonce")
    if not student_id or not nonce:
        return _fail_with_log(db, location, student_id, "missing_claims", "Token missing required claims")

    qr_session = _get_qr_session(db, nonce)
    if not qr_session:
        return _fail_with_log(db, location, student_id, "unknown_nonce", "QR session not found")

    now = datetime.now(timezone.utc)
    expires_at = qr_session.expires_at.replace(tzinfo=timezone.utc)
    if expires_at < now:
        return _fail_with_log(db, location, student_id, "expired", "QR code has expired")

    student = db.get(models.Student, student_id)
    if not student or not student.is_active:
        return _fail_with_log(db, location, student_id, "inactive", "Student is not active")

    qr_session.location_slug = location.slug
    qr_session.consumed = True
    db.add(qr_session)

    log = _log_access(db, student.id, location, "ALLOWED", None)
    db.flush()
    db.commit()

    return {
        "allowed": True,
        "student": {"id": student.id, "name": student.full_name},
        "location": {"slug": location.slug, "name": location.name},
        "scanned_at": log.scanned_at,
    }


def _get_location(db: Session, slug: str) -> Optional[models.Location]:
    stmt = select(models.Location).where(models.Location.slug == slug)
    return db.execute(stmt).scalar_one_or_none()


def _get_qr_session(db: Session, nonce: str) -> Optional[models.QrSession]:
    stmt = select(models.QrSession).where(models.QrSession.nonce == nonce)
    return db.execute(stmt).scalar_one_or_none()


def _log_access(
    db: Session,
    student_id: Optional[str],
    location: models.Location,
    status_label: str,
    reason: Optional[str],
) -> models.AccessLog:
    log = models.AccessLog(
        student_id=student_id,
        location_id=location.id,
        location_slug=location.slug,
        status=status_label,
        reason=reason,
    )
    db.add(log)
    return log


def _fail_with_log(db: Session, location: models.Location, student_id: Optional[str], reason_code: str, message: str):
    _log_access(db, student_id, location, "DENIED", reason_code)
    db.flush()
    db.commit()
    return _build_response(False, message)


def _build_response(allowed: bool, message: str):
    return {"allowed": allowed, "reason": message}
