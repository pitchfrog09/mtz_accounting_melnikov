from abc import ABC, abstractmethod
from typing import List, Optional

from src.domain.entities import Item, Cell, Stock, Order


class AbstractItemRepository(ABC):
    @abstractmethod
    async def get_by_id(self, item_id: int) -> Optional[Item]:
        pass

    @abstractmethod
    async def get_by_code(self, code: str) -> Optional[Item]:
        pass

    @abstractmethod
    async def list_all(self) -> List[Item]:
        pass

    @abstractmethod
    async def add(self, item: Item) -> Item:
        pass

    @abstractmethod
    async def update(self, item: Item) -> Item:
        pass

    @abstractmethod
    async def delete(self, item_id: int) -> None:
        pass


class AbstractCellRepository(ABC):
    @abstractmethod
    async def get_by_id(self, cell_id: int) -> Optional[Cell]:
        pass

    @abstractmethod
    async def list_all(self) -> List[Cell]:
        pass

    @abstractmethod
    async def add(self, cell: Cell) -> Cell:
        pass

    @abstractmethod
    async def update(self, cell: Cell) -> Cell:
        pass

    @abstractmethod
    async def delete(self, cell_id: int) -> None:
        pass

    @abstractmethod
    async def save(self, cell: Cell) -> None:
        pass


class AbstractStockRepository(ABC):
    @abstractmethod
    async def get_by_item_and_cell(self, item_id: int, cell_id: int) -> Optional[Stock]:
        pass

    @abstractmethod
    async def list_all(self) -> List[Stock]:
        pass

    @abstractmethod
    async def list_by_item(self, item_id: int) -> List[Stock]:
        pass

    @abstractmethod
    async def save(self, stock: Stock) -> None:
        pass


class AbstractOrderRepository(ABC):
    @abstractmethod
    async def save(self, order: Order) -> Order:
        pass

    @abstractmethod
    async def list_all(self) -> List[Order]:
        pass

    @abstractmethod
    async def get_by_id(self, order_id: int) -> Optional[Order]:
        pass