from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import MovementType


class InventoryMovementCreate(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
    note: str | None = Field(default=None, max_length=255)


class InventoryMovementResponse(BaseModel):
    id: int
    product_id: int
    user_id: int
    movement_type: MovementType
    quantity: int
    note: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
