from typing import Dict, List, Optional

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
        self._counter = 1

    async def add(self, item: Item) -> Item:
        if item.id is None:
            item.id = self._counter
            self._counter += 1
        self._data[item.id] = item
        return item

    async def get_by_id(self, item_id: int) -> Optional[Item]:
        return self._data.get(item_id)

    async def get_by_code(self, code: str) -> Optional[Item]:
        for item in self._data.values():
            if item.code == code:
                return item
        return None

    async def list_all(self) -> List[Item]:
        return list(self._data.values())

    async def update(self, item: Item) -> Item:
        self._data[item.id] = item
        return item

    async def delete(self, item_id: int) -> None:
        self._data.pop(item_id, None)


class InMemoryCellRepository(AbstractCellRepository):
    def __init__(self):
        self._data: Dict[int, Cell] = {}
        self._counter = 1

    async def add(self, cell: Cell) -> Cell:
        if cell.id is None:
            cell.id = self._counter
            self._counter += 1
        self._data[cell.id] = cell
        return cell

    async def get_by_id(self, cell_id: int) -> Optional[Cell]:
        return self._data.get(cell_id)

    async def list_all(self) -> List[Cell]:
        return list(self._data.values())

    async def update(self, cell: Cell) -> Cell:
        self._data[cell.id] = cell
        return cell

    async def delete(self, cell_id: int) -> None:
        self._data.pop(cell_id, None)

    async def save(self, cell: Cell) -> None:
        self._data[cell.id] = cell


class InMemoryStockRepository(AbstractStockRepository):
    def __init__(self):
        self._data: Dict[str, Stock] = {}
        self._counter = 1

    async def get_by_item_and_cell(self, item_id: int, cell_id: int) -> Optional[Stock]:
        return self._data.get(f"{item_id}_{cell_id}")

    async def list_all(self) -> List[Stock]:
        return list(self._data.values())

    async def list_by_item(self, item_id: int) -> List[Stock]:
        return [s for s in self._data.values() if s.item_id == item_id]

    async def save(self, stock: Stock) -> None:
        if stock.id is None:
            stock.id = self._counter
            self._counter += 1
        self._data[f"{stock.item_id}_{stock.cell_id}"] = stock


class InMemoryOrderRepository(AbstractOrderRepository):
    def __init__(self):
        self._orders: Dict[int, Order] = {}
        self._counter = 1

    async def save(self, order: Order) -> Order:
        if order.id is None:
            order.id = self._counter
            self._counter += 1
        self._orders[order.id] = order
        return order

    async def list_all(self) -> List[Order]:
        return list(self._orders.values())

    async def get_by_id(self, order_id: int) -> Optional[Order]:
        return self._orders.get(order_id)