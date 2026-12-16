# src/adapters/memory_repo.py
from typing import Dict, Optional
from src.domain.entities import Item, Cell, Stock, Order
from src.domain.interfaces import (
    AbstractItemRepository,
    AbstractCellRepository,
    AbstractStockRepository,
    AbstractOrderRepository,
)


class InMemoryItemRepository(AbstractItemRepository):
    def __init__(self):
        self._data: Dict[int, Item] = {}

    def add(self, item: Item):
        self._data[item.id] = item

    def get_by_id(self, item_id: int) -> Optional[Item]:
        return self._data.get(item_id)


class InMemoryCellRepository(AbstractCellRepository):
    def __init__(self):
        self._data: Dict[int, Cell] = {}

    def add(self, cell: Cell):
        self._data[cell.id] = cell

    def get_by_id(self, cell_id: int) -> Optional[Cell]:
        return self._data.get(cell_id)

    def save(self, cell: Cell) -> None:
        self._data[cell.id] = cell


class InMemoryStockRepository(AbstractStockRepository):
    def __init__(self):
        self._data: Dict[str, Stock] = {}

    def get_by_item_and_cell(self, item_id: int, cell_id: int) -> Optional[Stock]:
        key = f"{item_id}_{cell_id}"
        return self._data.get(key)

    def save(self, stock: Stock) -> None:
        key = f"{stock.item_id}_{stock.cell_id}"
        self._data[key] = stock


class InMemoryOrderRepository(AbstractOrderRepository):
    def __init__(self):
        self._orders: Dict[int, Order] = {}
        self._counter = 1

    def save(self, order: Order) -> Order:
        if order.id is None:
            order.id = self._counter
            self._counter += 1
        self._orders[order.id] = order
        return order