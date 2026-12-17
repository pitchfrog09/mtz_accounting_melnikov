from unittest.mock import AsyncMock

import pytest
from src.domain.entities import Cell, Item
from src.domain.exceptions import (
    InsufficientCellCapacityError,
    ItemNotFoundError,
)
from src.services.capacity import CheckCellCapacityService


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
async def test_capacity_service_success() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    item_repo.get_by_id.return_value = _make_item(volume_per_unit=0.5)
    cell_repo.get_by_id.return_value = _make_cell(max_capacity=10.0, occupied=2.0)

    service = CheckCellCapacityService(cell_repo=cell_repo, item_repo=item_repo)
    assert await service.execute(cell_id=1, item_id=1, quantity=4) is True

    item_repo.get_by_id.assert_awaited_once_with(1)
    cell_repo.get_by_id.assert_awaited_once_with(1)
    cell_repo.save.assert_not_called()


@pytest.mark.asyncio
async def test_capacity_service_item_not_found() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    item_repo.get_by_id.return_value = None

    service = CheckCellCapacityService(cell_repo=cell_repo, item_repo=item_repo)
    with pytest.raises(ItemNotFoundError):
        await service.execute(cell_id=1, item_id=999, quantity=4)

    cell_repo.get_by_id.assert_not_called()


@pytest.mark.asyncio
async def test_capacity_service_cell_not_found() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    item_repo.get_by_id.return_value = _make_item()
    cell_repo.get_by_id.return_value = None

    service = CheckCellCapacityService(cell_repo=cell_repo, item_repo=item_repo)
    with pytest.raises(ValueError):
        await service.execute(cell_id=999, item_id=1, quantity=4)


@pytest.mark.asyncio
async def test_capacity_service_exceeded() -> None:
    item_repo = AsyncMock()
    cell_repo = AsyncMock()
    item_repo.get_by_id.return_value = _make_item(volume_per_unit=0.5)
    cell_repo.get_by_id.return_value = _make_cell(max_capacity=10.0, occupied=9.5)

    service = CheckCellCapacityService(cell_repo=cell_repo, item_repo=item_repo)
    with pytest.raises(InsufficientCellCapacityError):
        await service.execute(cell_id=1, item_id=1, quantity=3)

    cell_repo.save.assert_not_called()
