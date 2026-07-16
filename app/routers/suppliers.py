from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.user import User
from app.schemas.supplier import SupplierCreate, SupplierResponse, SupplierUpdate
from app.utils.security import get_current_active_user, require_admin


router = APIRouter(prefix="/suppliers", tags=["Suppliers"])


def get_supplier_or_404(db: Session, supplier_id: int) -> Supplier:
    supplier = db.get(Supplier, supplier_id)
    if supplier is None:
        raise HTTPException(status_code=404, detail="Supplier not found.")
    return supplier


def supplier_name_exists(db: Session, name: str, excluded_id: int | None = None) -> bool:
    statement = select(Supplier.id).where(func.lower(Supplier.name) == name.lower())
    if excluded_id is not None:
        statement = statement.where(Supplier.id != excluded_id)
    return db.scalar(statement) is not None


@router.get("", response_model=list[SupplierResponse])
def list_suppliers(
    db: Session = Depends(get_db), _: User = Depends(get_current_active_user)
) -> list[Supplier]:
    return list(db.scalars(select(Supplier).order_by(Supplier.name)).all())


@router.get("/{supplier_id}", response_model=SupplierResponse)
def get_supplier(
    supplier_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)
) -> Supplier:
    return get_supplier_or_404(db, supplier_id)


@router.post("", response_model=SupplierResponse, status_code=status.HTTP_201_CREATED)
def create_supplier(
    supplier_data: SupplierCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Supplier:
    if supplier_name_exists(db, supplier_data.name):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Supplier name already exists.")

    supplier = Supplier(**supplier_data.model_dump())
    db.add(supplier)
    db.commit()
    db.refresh(supplier)
    return supplier


@router.patch("/{supplier_id}", response_model=SupplierResponse)
def update_supplier(
    supplier_id: int,
    supplier_data: SupplierUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Supplier:
    supplier = get_supplier_or_404(db, supplier_id)
    updates = supplier_data.model_dump(exclude_unset=True)

    new_name = updates.get("name")
    if new_name is not None and supplier_name_exists(db, new_name, supplier.id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Supplier name already exists.")

    for field, value in updates.items():
        if field != "name" or value is not None:
            setattr(supplier, field, value)

    db.commit()
    db.refresh(supplier)
    return supplier


@router.delete("/{supplier_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_supplier(
    supplier_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Response:
    supplier = get_supplier_or_404(db, supplier_id)
    product_id = db.scalar(select(Product.id).where(Product.supplier_id == supplier.id).limit(1))
    if product_id is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Supplier cannot be deleted because it has products.",
        )

    db.delete(supplier)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
