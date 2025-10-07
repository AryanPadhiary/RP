from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from .. import models, schemas
from ..database import get_db
from ..deps import get_current_student
from ..security import create_access_token, verify_password

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/token", response_model=schemas.Token)
def login_for_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    stmt = select(models.Student).where(models.Student.email == form_data.username.lower())
    student = db.execute(stmt).scalar_one_or_none()
    if not student or not verify_password(form_data.password, student.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Incorrect email or password")
    access_token = create_access_token(subject=student.id)
    return schemas.Token(access_token=access_token)


@router.get("/me", response_model=schemas.StudentPublic)
def read_users_me(current_student: models.Student = Depends(get_current_student)):
    return schemas.StudentPublic(
        id=current_student.id,
        email=current_student.email,
        full_name=current_student.full_name,
        created_at=current_student.created_at,
    )
