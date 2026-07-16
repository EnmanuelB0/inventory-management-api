from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.database import SessionLocal
from app.routers import auth, categories, inventory, products, suppliers, users
from app.utils.initial_data import create_initial_admin


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Create the configured administrator after database migrations are applied."""
    db = SessionLocal()
    try:
        create_initial_admin(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="Inventory Management API",
    description="API to manage products and inventory movements for a small business.",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(suppliers.router)
app.include_router(products.router)
app.include_router(inventory.router)


@app.get("/", tags=["Health"])
def read_root() -> dict[str, str]:
    """Confirm that the API is running."""
    return {"message": "Inventory Management API is running"}
