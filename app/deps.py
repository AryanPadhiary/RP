from fastapi import Depends, Header, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from . import models
from .database import get_db
from .security import InvalidTokenError, decode_token_safe


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_student(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> models.Student:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = decode_token_safe(token)
        student_id: str | None = payload.get("sub")
        if student_id is None:
            raise credentials_exception
    except InvalidTokenError as exc:
        raise credentials_exception from exc

    student = db.get(models.Student, student_id)
    if not student or not student.is_active:
        raise credentials_exception
    return student


def get_scanner_slug(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> str:
    from .config import settings

    if not x_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Scanner API key required")

    for slug, key in settings.scanner_api_keys.items():
        if x_api_key == key:
            return slug
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Invalid scanner API key")
