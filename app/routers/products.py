from math import ceil

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.category import Category
from app.models.inventory_movement import InventoryMovement
from app.models.product import Product
from app.models.supplier import Supplier
from app.models.user import User
from app.schemas.product import ProductCreate, ProductListResponse, ProductResponse, ProductUpdate
from app.utils.security import get_current_active_user, require_admin


router = APIRouter(prefix="/products", tags=["Products"])


def get_product_or_404(db: Session, product_id: int) -> Product:
    product = db.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return product


def validate_category_and_supplier(db: Session, category_id: int, supplier_id: int) -> None:
    if db.get(Category, category_id) is None:
        raise HTTPException(status_code=404, detail="Category not found.")
    if db.get(Supplier, supplier_id) is None:
        raise HTTPException(status_code=404, detail="Supplier not found.")


def sku_exists(db: Session, sku: str, excluded_id: int | None = None) -> bool:
    statement = select(Product.id).where(Product.sku == sku)
    if excluded_id is not None:
        statement = statement.where(Product.id != excluded_id)
    return db.scalar(statement) is not None


@router.get("", response_model=ProductListResponse)
def list_products(
    search: str | None = Query(default=None, min_length=1, max_length=150),
    category_id: int | None = Query(default=None, gt=0),
    page: int = Query(default=1, ge=1),
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db),
    _: User = Depends(get_current_active_user),
) -> dict[str, object]:
    statement = select(Product).where(Product.is_active.is_(True))

    if search is not None:
        statement = statement.where(Product.name.ilike(f"%{search.strip()}%"))
    if category_id is not None:
        statement = statement.where(Product.category_id == category_id)

    total = db.scalar(select(func.count()).select_from(statement.subquery())) or 0
    products = db.scalars(
        statement.order_by(Product.name).offset((page - 1) * limit).limit(limit)
    ).all()

    return {
        "items": products,
        "page": page,
        "limit": limit,
        "total": total,
        "total_pages": ceil(total / limit) if total else 0,
    }


@router.get("/low-stock", response_model=list[ProductResponse])
def list_low_stock_products(
    db: Session = Depends(get_db), _: User = Depends(get_current_active_user)
) -> list[Product]:
    statement = (
        select(Product)
        .where(Product.is_active.is_(True), Product.stock <= Product.min_stock)
        .order_by(Product.stock, Product.name)
    )
    return list(db.scalars(statement).all())


@router.get("/{product_id}", response_model=ProductResponse)
def get_product(
    product_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)
) -> Product:
    return get_product_or_404(db, product_id)


@router.post("", response_model=ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(
    product_data: ProductCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Product:
    if sku_exists(db, product_data.sku):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists.")

    validate_category_and_supplier(db, product_data.category_id, product_data.supplier_id)
    product = Product(**product_data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.patch("/{product_id}", response_model=ProductResponse)
def update_product(
    product_id: int,
    product_data: ProductUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Product:
    product = get_product_or_404(db, product_id)
    updates = product_data.model_dump(exclude_unset=True)

    new_sku = updates.get("sku")
    if new_sku is not None and sku_exists(db, new_sku, product.id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="SKU already exists.")

    category_id = updates.get("category_id")
    supplier_id = updates.get("supplier_id")
    if category_id is not None and db.get(Category, category_id) is None:
        raise HTTPException(status_code=404, detail="Category not found.")
    if supplier_id is not None and db.get(Supplier, supplier_id) is None:
        raise HTTPException(status_code=404, detail="Supplier not found.")

    for field, value in updates.items():
        if field == "description" or value is not None:
            setattr(product, field, value)

    db.commit()
    db.refresh(product)
    return product


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(
    product_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Response:
    product = get_product_or_404(db, product_id)
    movement_id = db.scalar(
        select(InventoryMovement.id).where(InventoryMovement.product_id == product.id).limit(1)
    )
    if movement_id is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Product cannot be deleted because it has inventory movements.",
        )

    db.delete(product)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
