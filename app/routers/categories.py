from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.category import Category
from app.models.product import Product
from app.models.user import User
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.utils.security import get_current_active_user, require_admin


router = APIRouter(prefix="/categories", tags=["Categories"])


def get_category_or_404(db: Session, category_id: int) -> Category:
    category = db.get(Category, category_id)
    if category is None:
        raise HTTPException(status_code=404, detail="Category not found.")
    return category


def category_name_exists(db: Session, name: str, excluded_id: int | None = None) -> bool:
    statement = select(Category.id).where(func.lower(Category.name) == name.lower())
    if excluded_id is not None:
        statement = statement.where(Category.id != excluded_id)
    return db.scalar(statement) is not None


@router.get("", response_model=list[CategoryResponse])
def list_categories(
    db: Session = Depends(get_db), _: User = Depends(get_current_active_user)
) -> list[Category]:
    return list(db.scalars(select(Category).order_by(Category.name)).all())


@router.get("/{category_id}", response_model=CategoryResponse)
def get_category(
    category_id: int, db: Session = Depends(get_db), _: User = Depends(get_current_active_user)
) -> Category:
    return get_category_or_404(db, category_id)


@router.post("", response_model=CategoryResponse, status_code=status.HTTP_201_CREATED)
def create_category(
    category_data: CategoryCreate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Category:
    if category_name_exists(db, category_data.name):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists.")

    category = Category(**category_data.model_dump())
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.patch("/{category_id}", response_model=CategoryResponse)
def update_category(
    category_id: int,
    category_data: CategoryUpdate,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Category:
    category = get_category_or_404(db, category_id)
    updates = category_data.model_dump(exclude_unset=True)

    new_name = updates.get("name")
    if new_name is not None and category_name_exists(db, new_name, category.id):
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Category name already exists.")

    for field, value in updates.items():
        if field != "name" or value is not None:
            setattr(category, field, value)

    db.commit()
    db.refresh(category)
    return category


@router.delete("/{category_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_category(
    category_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_admin),
) -> Response:
    category = get_category_or_404(db, category_id)
    product_id = db.scalar(select(Product.id).where(Product.category_id == category.id).limit(1))
    if product_id is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Category cannot be deleted because it has products.",
        )

    db.delete(category)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
