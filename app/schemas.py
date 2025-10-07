from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int


class StudentBase(BaseModel):
    id: str
    email: EmailStr
    full_name: str


class StudentPublic(StudentBase):
    created_at: datetime


class QrTokenResponse(BaseModel):
    token: str
    expires_at: datetime
    nonce: str
    qr_image: str


class AccessLogCreate(BaseModel):
    token: str
    location_slug: str


class AccessLogPublic(BaseModel):
    id: str
    student_id: str
    student_name: str
    location_slug: str
    location_name: str
    status: str
    reason: Optional[str]
    scanned_at: datetime
