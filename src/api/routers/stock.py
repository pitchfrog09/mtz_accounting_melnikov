from typing import List

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.adapters.postgres.database import get_session
from src.adapters.postgres.repositories import (
    PostgresItemRepository,
    PostgresCellRepository,
    PostgresStockRepository,
    PostgresOrderRepository,
)
from src.api.dependencies import require_roles
from src.api.schemas import ReceptionCreate, StockResponse
from src.services.reception import ReceiveItemService

router = APIRouter(prefix="/stock", tags=["stock"])

ALL_ROLES = ("Admin", "Worker", "Analyst")


@router.get("", response_model=List[StockResponse])
async def list_stock(
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles(*ALL_ROLES)),
):
    repo = PostgresStockRepository(session)
    return await repo.list_all()


@router.get("/{item_id}", response_model=List[StockResponse])
async def stock_by_item(
    item_id: int,
    session: AsyncSession = Depends(get_session),
    _=Depends(require_roles(*ALL_ROLES)),
):
    repo = PostgresStockRepository(session)
    return await repo.list_by_item(item_id)


@router.post("/reception", response_model=StockResponse, status_code=201)
async def reception(
    data: ReceptionCreate,
    session: AsyncSession = Depends(get_session),
    current_user=Depends(require_roles("Admin", "Worker")),
):
    item_repo = PostgresItemRepository(session)
    cell_repo = PostgresCellRepository(session)
    stock_repo = PostgresStockRepository(session)
    order_repo = PostgresOrderRepository(session)

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    await service.execute(
        storekeeper_id=current_user.id,
        cell_id=data.cell_id,
        item_id=data.item_id,
        quantity=data.quantity,
        price=data.price,
    )

    stock = await stock_repo.get_by_item_and_cell(data.item_id, data.cell_id)
    return stock