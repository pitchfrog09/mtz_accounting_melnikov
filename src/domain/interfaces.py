# src/domain/interfaces.py
from abc import ABC, abstractmethod
from typing import Optional
from src.domain.entities import Item, Cell, Stock, Order


class AbstractItemRepository(ABC):
    @abstractmethod
    def get_by_id(self, item_id: int) -> Optional[Item]:
        pass


class AbstractCellRepository(ABC):
    @abstractmethod
    def get_by_id(self, cell_id: int) -> Optional[Cell]:
        pass

    @abstractmethod
    def save(self, cell: Cell) -> None:
        pass


class AbstractStockRepository(ABC):
    @abstractmethod
    def get_by_item_and_cell(self, item_id: int, cell_id: int) -> Optional[Stock]:
        pass

    @abstractmethod
    def save(self, stock: Stock) -> None:
        pass


class AbstractOrderRepository(ABC):
    @abstractmethod
    def save(self, order: Order) -> Order:
        pass