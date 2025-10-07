import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Student(Base):
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email: Mapped[str] = mapped_column(String, unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String)
    full_name: Mapped[str] = mapped_column(String)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    qr_sessions: Mapped[list["QrSession"]] = relationship(back_populates="student", cascade="all, delete-orphan")
    access_logs: Mapped[list["AccessLog"]] = relationship(back_populates="student", cascade="all, delete-orphan")


class Location(Base):
    __tablename__ = "locations"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name: Mapped[str] = mapped_column(String, unique=True)
    slug: Mapped[str] = mapped_column(String, unique=True, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    access_logs: Mapped[list["AccessLog"]] = relationship(back_populates="location", cascade="all, delete-orphan")


class QrSession(Base):
    __tablename__ = "qr_sessions"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("students.id", ondelete="CASCADE"), index=True, nullable=True)
    nonce: Mapped[str] = mapped_column(String, unique=True, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    location_slug: Mapped[Optional[str]] = mapped_column(String, nullable=True)
    consumed: Mapped[bool] = mapped_column(Boolean, default=False)

    student: Mapped[Optional[Student]] = relationship(back_populates="qr_sessions")


class AccessLog(Base):
    __tablename__ = "access_logs"

    id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    student_id: Mapped[Optional[str]] = mapped_column(String, ForeignKey("students.id", ondelete="CASCADE"), index=True, nullable=True)
    location_id: Mapped[str] = mapped_column(ForeignKey("locations.id", ondelete="CASCADE"), index=True)
    location_slug: Mapped[str] = mapped_column(String, index=True)
    status: Mapped[str] = mapped_column(String)
    reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    scanned_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, index=True)

    student: Mapped[Optional[Student]] = relationship(back_populates="access_logs")
    location: Mapped[Location] = relationship(back_populates="access_logs")
