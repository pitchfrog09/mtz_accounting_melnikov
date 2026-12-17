# src/domain/entities.py
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Optional

from src.domain.exceptions import (
    InsufficientCellCapacityError,
    InvalidQuantityError,
)


class OrderStatus(str, Enum):
    """Статусы документа оприходования/приемки."""

    DRAFT = "DRAFT"
    CONDUCTED = "CONDUCTED"


@dataclass
class Item:
    """Номенклатура МТЦ."""

    id: Optional[int]
    code: str
    title: str
    unit: str
    volume_per_unit: float


@dataclass
class Cell:
    """Ячейка на складе."""

    id: Optional[int]
    code: str
    max_capacity_volume: float
    current_occupied_volume: float = 0.0

    def can_accommodate(self, volume: float) -> bool:
        return (self.current_occupied_volume + volume) <= self.max_capacity_volume

    def allocate(self, volume: float) -> None:
        if not self.can_accommodate(volume):
            raise InsufficientCellCapacityError(
                f"Нельзя добавить {volume} м3. В ячейке {self.code} свободно только "
                f"{self.max_capacity_volume - self.current_occupied_volume} м3"
            )
        self.current_occupied_volume += volume


@dataclass
class Stock:
    """Запись об остатке товара в ячейке."""

    id: Optional[int]
    item_id: int
    cell_id: int
    quantity: int


@dataclass
class OrderItem:
    """Строка в документе приемки."""

    item_id: int
    quantity: int
    price: float


@dataclass
class Order:
    """Документ приемки товара."""

    id: Optional[int]
    doc_number: str
    created_at: datetime
    storekeeper_id: int
    status: OrderStatus = OrderStatus.DRAFT
    items: list[OrderItem] = field(default_factory=list)

    def add_item(self, item_id: int, quantity: int, price: float) -> None:
        if quantity <= 0:
            raise InvalidQuantityError("Количество товара должно быть больше 0!")
        self.items.append(OrderItem(item_id=item_id, quantity=quantity, price=price))

    def conduct(self) -> None:
        if not self.items:
            raise ValueError("Нельзя провести пустой документ без товаров!")
        self.status = OrderStatus.CONDUCTED
