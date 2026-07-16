from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.enums import MovementType
from app.models.inventory_movement import InventoryMovement
from app.models.user import User
from app.schemas.inventory import InventoryMovementCreate, InventoryMovementResponse
from app.services.inventory_service import register_inventory_movement
from app.utils.security import get_current_active_user


router = APIRouter(prefix="/inventory", tags=["Inventory"])


@router.get("/movements", response_model=list[InventoryMovementResponse])
def list_inventory_movements(
    product_id: int | None = Query(default=None, gt=0),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
) -> list[InventoryMovement]:
    statement = select(InventoryMovement).order_by(InventoryMovement.created_at.desc())
    if product_id is not None:
        statement = statement.where(InventoryMovement.product_id == product_id)
    return list(db.scalars(statement).all())


@router.post(
    "/entries", response_model=InventoryMovementResponse, status_code=status.HTTP_201_CREATED
)
def register_entry(
    movement_data: InventoryMovementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> InventoryMovement:
    return register_inventory_movement(db, movement_data, MovementType.ENTRY, current_user)


@router.post(
    "/exits", response_model=InventoryMovementResponse, status_code=status.HTTP_201_CREATED
)
def register_exit(
    movement_data: InventoryMovementCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> InventoryMovement:
    return register_inventory_movement(db, movement_data, MovementType.EXIT, current_user)
