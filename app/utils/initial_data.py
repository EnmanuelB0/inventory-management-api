from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models.enums import UserRole
from app.models.user import User
from app.utils.security import hash_password


def create_initial_admin(db: Session) -> None:
    """Create the administrator configured in .env only when it does not exist."""
    email = settings.initial_admin_email.lower()
    existing_user = db.scalar(select(User).where(User.email == email))

    if existing_user is None:
        admin = User(
            name=settings.initial_admin_name,
            email=email,
            hashed_password=hash_password(settings.initial_admin_password),
            role=UserRole.ADMIN,
        )
        db.add(admin)
        db.commit()
