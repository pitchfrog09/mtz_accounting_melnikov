from datetime import datetime

from src.domain.entities import Order, Stock
from src.domain.interfaces import (
    AbstractCellRepository,
    AbstractItemRepository,
    AbstractOrderRepository,
    AbstractStockRepository,
)
from src.services.capacity import CheckCellCapacityService


class ReceiveItemService:
    def __init__(
        self,
        order_repo: AbstractOrderRepository,
        cell_repo: AbstractCellRepository,
        item_repo: AbstractItemRepository,
        stock_repo: AbstractStockRepository,
    ):
        self.order_repo = order_repo
        self.cell_repo = cell_repo
        self.item_repo = item_repo
        self.stock_repo = stock_repo
        self.capacity_service = CheckCellCapacityService(cell_repo, item_repo)

    async def execute(
        self,
        storekeeper_id: int,
        cell_id: int,
        item_id: int,
        quantity: int,
        price: float,
    ) -> Order:
        # 1. Проверка вместимости
        await self.capacity_service.execute(
            cell_id=cell_id, item_id=item_id, quantity=quantity
        )

        # 2. Создание и проведение документа
        order = Order(
            id=None,
            doc_number=f"REC-{int(datetime.now().timestamp())}",
            created_at=datetime.now(),
            storekeeper_id=storekeeper_id,
        )
        order.add_item(item_id=item_id, quantity=quantity, price=price)
        order.conduct()
        saved_order = await self.order_repo.save(order)

        # Шаг 3: занимаем объем в ячейке
        item = await self.item_repo.get_by_id(item_id)
        cell = await self.cell_repo.get_by_id(cell_id)
        # После успешной проверки capacity_service гарантированно,
        # что оба объекта существуют — assert сужает типы для mypy
        assert item is not None
        assert cell is not None
        cell.allocate(item.volume_per_unit * quantity)
        await self.cell_repo.save(cell)

        # 4. Обновляем остаток
        stock = await self.stock_repo.get_by_item_and_cell(
            item_id=item_id, cell_id=cell_id
        )
        if stock:
            stock.quantity += quantity
        else:
            stock = Stock(id=None, item_id=item_id, cell_id=cell_id, quantity=quantity)
        await self.stock_repo.save(stock)

        return saved_order
