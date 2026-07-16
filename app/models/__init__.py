"""Import every model so Alembic can discover its table metadata."""

from app.models.category import Category
from app.models.inventory_movement import InventoryMovement
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.user import User

__all__ = ["Category", "InventoryMovement", "Product", "Supplier", "User"]
