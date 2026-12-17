from unittest.mock import AsyncMock

import pytest
from src.domain.entities import Cell, Item, OrderStatus, Stock
from src.domain.exceptions import (
    InsufficientCellCapacityError,
    InvalidQuantityError,
    ItemNotFoundError,
)
from src.services.reception import ReceiveItemService


def _make_item(volume_per_unit: float = 0.5) -> Item:
    return Item(
        id=1,
        code="ITM-001",
        title="Средство для мытья полов",
        unit="л",
        volume_per_unit=volume_per_unit,
    )


def _make_cell(max_capacity: float = 10.0, occupied: float = 0.0) -> Cell:
    return Cell(
        id=1,
        code="A-01",
        max_capacity_volume=max_capacity,
        current_occupied_volume=occupied,
    )


@pytest.mark.asyncio
async def test_reception_success_new_stock() -> None:
    item = _make_item()
    cell = _make_cell()

    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = item
    cell_repo.get_by_id.return_value = cell
    stock_repo.get_by_item_and_cell.return_value = None  # остатка ещё нет

    saved_orders: list = []

    async def fake_save(order):
        order.id = 1
        saved_orders.append(order)
        return order

    order_repo.save.side_effect = fake_save

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    result = await service.execute(
        storekeeper_id=101, cell_id=1, item_id=1, quantity=2, price=250.0
    )

    # 1. Документ создан и проведён
    assert len(saved_orders) == 1
    saved = saved_orders[0]
    assert saved.status == OrderStatus.CONDUCTED
    assert len(saved.items) == 1
    assert saved.items[0].item_id == 1
    assert saved.items[0].quantity == 2
    assert saved.items[0].price == 250.0
    assert result is saved

    # 2. Ячейка заняла объём (2 * 0.5 = 1.0)
    assert cell.current_occupied_volume == 1.0
    cell_repo.save.assert_awaited_once()

    # 3. Остаток создан
    stock_repo.save.assert_awaited_once()
    saved_stock = stock_repo.save.call_args.args[0]
    assert saved_stock.item_id == 1
    assert saved_stock.cell_id == 1
    assert saved_stock.quantity == 2


@pytest.mark.asyncio
async def test_reception_success_existing_stock() -> None:
    item = _make_item()
    cell = _make_cell()
    existing_stock = Stock(id=5, item_id=1, cell_id=1, quantity=3)

    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = item
    cell_repo.get_by_id.return_value = cell
    stock_repo.get_by_item_and_cell.return_value = existing_stock

    async def fake_save(order):
        order.id = 1
        return order

    order_repo.save.side_effect = fake_save

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    await service.execute(
        storekeeper_id=101, cell_id=1, item_id=1, quantity=2, price=250.0
    )

    assert existing_stock.quantity == 5
    stock_repo.save.assert_awaited_once_with(existing_stock)


@pytest.mark.asyncio
async def test_reception_item_not_found() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = None
    cell_repo.get_by_id.return_value = _make_cell()

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    with pytest.raises(ItemNotFoundError):
        await service.execute(
            storekeeper_id=101, cell_id=1, item_id=999, quantity=2, price=250.0
        )

    order_repo.save.assert_not_called()
    cell_repo.save.assert_not_called()
    stock_repo.save.assert_not_called()


@pytest.mark.asyncio
async def test_reception_cell_not_found() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = _make_item()
    cell_repo.get_by_id.return_value = None

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    with pytest.raises(ValueError):
        await service.execute(
            storekeeper_id=101, cell_id=999, item_id=1, quantity=2, price=250.0
        )

    order_repo.save.assert_not_called()


@pytest.mark.asyncio
async def test_reception_insufficient_capacity() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = _make_item(volume_per_unit=0.5)
    cell_repo.get_by_id.return_value = _make_cell(max_capacity=10.0, occupied=9.8)

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    with pytest.raises(InsufficientCellCapacityError):
        await service.execute(
            storekeeper_id=101, cell_id=1, item_id=1, quantity=2, price=250.0
        )

    order_repo.save.assert_not_called()
    cell_repo.save.assert_not_called()


@pytest.mark.asyncio
async def test_reception_invalid_quantity() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = _make_item()
    cell_repo.get_by_id.return_value = _make_cell()

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    with pytest.raises(InvalidQuantityError):
        await service.execute(
            storekeeper_id=101, cell_id=1, item_id=1, quantity=0, price=250.0
        )

    order_repo.save.assert_not_called()
    cell_repo.save.assert_not_called()
    stock_repo.save.assert_not_called()


@pytest.mark.asyncio
async def test_reception_save_error_keeps_state_consistent() -> None:
    item = _make_item()
    cell = _make_cell()

    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    stock_repo = AsyncMock()
    order_repo = AsyncMock()

    item_repo.get_by_id.return_value = item
    cell_repo.get_by_id.return_value = cell

    order_repo.save.side_effect = RuntimeError("DB is down")

    service = ReceiveItemService(order_repo, cell_repo, item_repo, stock_repo)
    with pytest.raises(RuntimeError):
        await service.execute(
            storekeeper_id=101, cell_id=1, item_id=1, quantity=2, price=250.0
        )

    # Состояние ячейки не изменилось — allocate() не был вызван
    assert cell.current_occupied_volume == 0.0
    cell_repo.save.assert_not_called()
    stock_repo.save.assert_not_called()
