import base64
import secrets
from io import BytesIO
from datetime import timezone

import qrcode
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from .. import models, schemas
from ..config import settings
from ..database import get_db
from ..deps import get_current_student
from ..security import create_qr_token

router = APIRouter(prefix="/qr", tags=["qr"])


@router.post("/issue", response_model=schemas.QrTokenResponse)
def issue_qr_token(
    current_student: models.Student = Depends(get_current_student),
    db: Session = Depends(get_db),
):
    nonce = secrets.token_urlsafe(16)
    payload = {
        "sub": current_student.id,
        "nonce": nonce,
        "student_name": current_student.full_name,
        "type": "qr",
    }
    token, expires_at = create_qr_token(payload, settings.qr_token_expire_seconds)

    session = models.QrSession(
        student_id=current_student.id,
        nonce=nonce,
        expires_at=expires_at.astimezone(timezone.utc).replace(tzinfo=None),
    )
    db.add(session)
    db.commit()

    image_data = _build_qr_image(token)

    return schemas.QrTokenResponse(token=token, expires_at=expires_at, nonce=nonce, qr_image=image_data)


def _build_qr_image(token: str) -> str:
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=4, box_size=12)
    qr.add_data(token)
    qr.make(fit=True)
    image = qr.make_image(fill_color="black", back_color="white")
    buffer = BytesIO()
    image.save(buffer, format="PNG")
    base64_img = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{base64_img}"

