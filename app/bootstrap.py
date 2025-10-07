from sqlalchemy import select

from . import models
from .database import Base, db_session, engine
from .security import get_password_hash


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    with db_session() as db:
        # Seed locations
        existing_locations = db.execute(select(models.Location)).scalars().all()
        if not existing_locations:
            db.add_all(
                [
                    models.Location(name="Hostel Entrance", slug="hostel", description="Main hostel gate"),
                    models.Location(name="Student Mess", slug="mess", description="Dining hall entry"),
                ]
            )

        # Seed students
        existing_students = db.execute(select(models.Student)).scalars().all()
        if not existing_students:
            db.add_all(
                [
                    models.Student(
                        email="alice@example.edu",
                        full_name="Alice Johnson",
                        hashed_password=get_password_hash("password123"),
                    ),
                    models.Student(
                        email="bob@example.edu",
                        full_name="Bob Singh",
                        hashed_password=get_password_hash("password123"),
                    ),
                ]
            )

        db.flush()
