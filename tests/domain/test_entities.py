from datetime import datetime

import pytest
from src.domain.entities import Cell, Order, OrderStatus
from src.domain.exceptions import (
    InsufficientCellCapacityError,
    InvalidQuantityError,
)

# ----------------- Cell.can_accommodate -----------------


def test_cell_can_accommodate_sufficient_space() -> None:
    cell = Cell(
        id=1, code="A-01", max_capacity_volume=10.0, current_occupied_volume=4.0
    )
    assert cell.can_accommodate(5.0) is True


def test_cell_can_accommodate_exact_capacity() -> None:
    cell = Cell(
        id=1, code="A-01", max_capacity_volume=10.0, current_occupied_volume=4.0
    )
    assert cell.can_accommodate(6.0) is True


def test_cell_cannot_exceed_capacity() -> None:
    cell = Cell(
        id=1, code="A-01", max_capacity_volume=10.0, current_occupied_volume=8.0
    )
    assert cell.can_accommodate(3.0) is False


def test_cell_cannot_accommodate_when_full() -> None:
    cell = Cell(
        id=1, code="A-01", max_capacity_volume=10.0, current_occupied_volume=10.0
    )
    assert cell.can_accommodate(0.1) is False


# ----------------- Cell.allocate -----------------


def test_allocate_increases_occupied_volume() -> None:
    cell = Cell(
        id=1, code="A-01", max_capacity_volume=10.0, current_occupied_volume=4.0
    )
    cell.allocate(3.0)
    assert cell.current_occupied_volume == 7.0


def test_allocate_raises_when_capacity_exceeded() -> None:
    cell = Cell(id=1, code="A-01", max_capacity_volume=5.0, current_occupied_volume=4.0)
    with pytest.raises(InsufficientCellCapacityError):
        cell.allocate(2.0)
    # Занятый объём не должен измениться после ошибки
    assert cell.current_occupied_volume == 4.0


# ----------------- Order.add_item / Order.conduct -----------------


def _make_order() -> Order:
    return Order(
        id=None,
        doc_number="REC-1",
        created_at=datetime.now(),
        storekeeper_id=1,
    )


def test_order_add_item_success() -> None:
    order = _make_order()
    order.add_item(item_id=1, quantity=5, price=100.0)
    assert len(order.items) == 1
    assert order.items[0].item_id == 1
    assert order.items[0].quantity == 5
    assert order.items[0].price == 100.0


def test_order_add_item_zero_quantity_raises() -> None:
    order = _make_order()
    with pytest.raises(InvalidQuantityError):
        order.add_item(item_id=1, quantity=0, price=100.0)
    assert order.items == []


def test_order_add_item_negative_quantity_raises() -> None:
    order = _make_order()
    with pytest.raises(InvalidQuantityError):
        order.add_item(item_id=1, quantity=-3, price=100.0)
    assert order.items == []


def test_order_conduct_success() -> None:
    order = _make_order()
    order.add_item(item_id=1, quantity=2, price=100.0)
    order.conduct()
    assert order.status == OrderStatus.CONDUCTED


def test_order_conduct_empty_raises() -> None:
    order = _make_order()
    with pytest.raises(ValueError):
        order.conduct()
    assert order.status == OrderStatus.DRAFT
