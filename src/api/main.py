from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy import select

from src.adapters.postgres.database import AsyncSessionFactory, engine
from src.adapters.postgres.models import UserModel
from src.api.routers import auth, cells, items, stock
from src.api.security import hash_password
from src.config import settings
from src.domain.exceptions import (
    DomainException,
    InsufficientCellCapacityError,
    InvalidQuantityError,
    ItemNotFoundError,
)


async def bootstrap_admin() -> None:
    async with AsyncSessionFactory() as session:
        result = await session.execute(
            select(UserModel).where(UserModel.role == "Admin")
        )
        if result.scalars().first() is None:
            admin = UserModel(
                username=settings.admin_username,
                full_name="Administrator",
                role="Admin",
                hashed_password=hash_password(settings.admin_password),
            )
            session.add(admin)
            await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await bootstrap_admin()
    yield
    await engine.dispose()


app = FastAPI(
    title="MTZ WMS API",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(auth.router, prefix="/api/v1")
app.include_router(items.router, prefix="/api/v1")
app.include_router(cells.router, prefix="/api/v1")
app.include_router(stock.router, prefix="/api/v1")


@app.exception_handler(ItemNotFoundError)
async def item_not_found_handler(request: Request, exc: ItemNotFoundError):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(InsufficientCellCapacityError)
async def capacity_handler(request: Request, exc: InsufficientCellCapacityError):
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.exception_handler(InvalidQuantityError)
async def invalid_quantity_handler(request: Request, exc: InvalidQuantityError):
    return JSONResponse(status_code=422, content={"detail": str(exc)})


@app.exception_handler(DomainException)
async def domain_handler(request: Request, exc: DomainException):
    return JSONResponse(status_code=400, content={"detail": str(exc)})
