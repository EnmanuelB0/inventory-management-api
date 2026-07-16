from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.enums import MovementType
from app.models.inventory_movement import InventoryMovement
from app.models.product import Product
from app.models.user import User
from app.schemas.inventory import InventoryMovementCreate


def register_inventory_movement(
    db: Session,
    movement_data: InventoryMovementCreate,
    movement_type: MovementType,
    current_user: User,
) -> InventoryMovement:
    """Save a movement and update the product stock in the same transaction."""
    product = db.get(Product, movement_data.product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    if not product.is_active:
        raise HTTPException(status_code=400, detail="Inactive products cannot receive movements.")
    if movement_type == MovementType.EXIT and product.stock < movement_data.quantity:
        raise HTTPException(status_code=400, detail="Insufficient stock for this exit.")

    if movement_type == MovementType.ENTRY:
        product.stock += movement_data.quantity
    else:
        product.stock -= movement_data.quantity

    movement = InventoryMovement(
        product_id=product.id,
        user_id=current_user.id,
        movement_type=movement_type,
        quantity=movement_data.quantity,
        note=movement_data.note,
    )
    db.add(movement)
    db.commit()
    db.refresh(movement)
    return movement
