import pytest

from src.domain.entities import Item, Cell, OrderStatus
from src.domain.exceptions import InsufficientCellCapacityError
from src.adapters.memory_repo import (
    InMemoryItemRepository,
    InMemoryCellRepository,
    InMemoryStockRepository,
    InMemoryOrderRepository,
)
from src.services.capacity import CheckCellCapacityService
from src.services.reception import ReceiveItemService

@pytest.mark.asyncio
async def test_capacity_check_success():
    item_repo = InMemoryItemRepository()
    cell_repo = InMemoryCellRepository()

    await item_repo.add(
        Item(id=1, code="ITM-1", title="Дрель", unit="шт", volume_per_unit=0.5)
    )
    await cell_repo.add(Cell(id=10, code="A-1", max_capacity_volume=10.0))

    service = CheckCellCapacityService(cell_repo, item_repo)
    assert await service.execute(cell_id=10, item_id=1, quantity=10) is True

@pytest.mark.asyncio
async def test_capacity_check_exceeded():
    item_repo = InMemoryItemRepository()
    cell_repo = InMemoryCellRepository()

    await item_repo.add(
        Item(id=1, code="ITM-BIG", title="Шкаф", unit="шт", volume_per_unit=3.0)
    )
    await cell_repo.add(Cell(id=10, code="A-1", max_capacity_volume=5.0))

    service = CheckCellCapacityService(cell_repo, item_repo)
    with pytest.raises(InsufficientCellCapacityError):
        await service.execute(cell_id=10, item_id=1, quantity=2)

@pytest.mark.asyncio
async def test_full_reception_process():
    item_repo = InMemoryItemRepository()
    cell_repo = InMemoryCellRepository()
    stock_repo = InMemoryStockRepository()
    order_repo = InMemoryOrderRepository()

    await item_repo.add(
        Item(id=1, code="ITM-1", title="Молоток", unit="шт", volume_per_unit=0.1)
    )
    await cell_repo.add(Cell(id=10, code="A-1", max_capacity_volume=10.0))

    reception_service = ReceiveItemService(
        order_repo, cell_repo, item_repo, stock_repo
    )
    order = await reception_service.execute(
        storekeeper_id=101, cell_id=10, item_id=1, quantity=5, price=500.0
    )

    assert order.id is not None
    assert order.status == OrderStatus.CONDUCTED

    updated_cell = await cell_repo.get_by_id(10)
    assert updated_cell.current_occupied_volume == 0.5

    stock = await stock_repo.get_by_item_and_cell(item_id=1, cell_id=10)
    assert stock is not None
    assert stock.quantity == 5