from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import UserRole
from app.models.user import User
from app.schemas.user import UserResponse, UserRoleUpdate
from app.utils.security import require_admin


router = APIRouter(prefix="/users", tags=["Users"])


@router.get("", response_model=list[UserResponse])
def list_users(
    db: Session = Depends(get_db), _: User = Depends(require_admin)
) -> list[User]:
    return list(db.scalars(select(User).order_by(User.name)).all())


@router.patch("/{user_id}/role", response_model=UserResponse)
def update_user_role(
    user_id: int,
    role_data: UserRoleUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(require_admin),
) -> User:
    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found.")

    if user.id == current_admin.id and role_data.role != UserRole.ADMIN:
        raise HTTPException(status_code=400, detail="You cannot remove your own administrator role.")

    user.role = role_data.role
    db.commit()
    db.refresh(user)
    return user
