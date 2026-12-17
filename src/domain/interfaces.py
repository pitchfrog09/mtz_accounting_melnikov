from abc import ABC, abstractmethod

from src.domain.entities import Cell, Item, Order, Stock


class AbstractItemRepository(ABC):
    @abstractmethod
    async def get_by_id(self, item_id: int) -> Item | None:
        pass

    @abstractmethod
    async def get_by_code(self, code: str) -> Item | None:
        pass

    @abstractmethod
    async def list_all(self) -> list[Item]:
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
    async def get_by_id(self, cell_id: int) -> Cell | None:
        pass

    @abstractmethod
    async def list_all(self) -> list[Cell]:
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
    async def get_by_item_and_cell(self, item_id: int, cell_id: int) -> Stock | None:
        pass

    @abstractmethod
    async def list_all(self) -> list[Stock]:
        pass

    @abstractmethod
    async def list_by_item(self, item_id: int) -> list[Stock]:
        pass

    @abstractmethod
    async def save(self, stock: Stock) -> None:
        pass


class AbstractOrderRepository(ABC):
    @abstractmethod
    async def save(self, order: Order) -> Order:
        pass

    @abstractmethod
    async def list_all(self) -> list[Order]:
        pass

    @abstractmethod
    async def get_by_id(self, order_id: int) -> Order | None:
        pass
