from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from src.adapters.postgres.models import (
    CellModel,
    ItemModel,
    OrderItemModel,
    OrderModel,
    StockModel,
)
from src.domain.entities import Cell, Item, Order, OrderItem, OrderStatus, Stock
from src.domain.interfaces import (
    AbstractCellRepository,
    AbstractItemRepository,
    AbstractOrderRepository,
    AbstractStockRepository,
)


class PostgresItemRepository(AbstractItemRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(m: ItemModel) -> Item:
        return Item(
            id=m.id,
            code=m.inventory_number,
            title=m.name,
            unit=m.unit,
            volume_per_unit=float(m.volume_per_unit or 0),
        )

    async def get_by_id(self, item_id: int) -> Optional[Item]:
        m = await self.session.get(ItemModel, item_id)
        return self._to_domain(m) if m else None

    async def get_by_code(self, code: str) -> Optional[Item]:
        stmt = select(ItemModel).where(ItemModel.inventory_number == code)
        m = (await self.session.execute(stmt)).scalars().first()
        return self._to_domain(m) if m else None

    async def list_all(self) -> list[Item]:
        stmt = select(ItemModel).order_by(ItemModel.id)
        rows = (await self.session.execute(stmt)).scalars().all()
        return [self._to_domain(m) for m in rows]

    async def add(self, item: Item) -> Item:
        m = ItemModel(
            inventory_number=item.code,
            name=item.title,
            category="",
            unit=item.unit,
            volume_per_unit=item.volume_per_unit,
        )
        self.session.add(m)
        await self.session.flush()
        await self.session.refresh(m)
        return self._to_domain(m)

    async def update(self, item: Item) -> Item:
        m = await self.session.get(ItemModel, item.id)
        if not m:
            raise ValueError("Item not found")
        m.inventory_number = item.code
        m.name = item.title
        m.unit = item.unit
        m.volume_per_unit = item.volume_per_unit
        await self.session.flush()
        return self._to_domain(m)

    async def delete(self, item_id: int) -> None:
        m = await self.session.get(ItemModel, item_id)
        if m:
            await self.session.delete(m)
            await self.session.flush()


class PostgresCellRepository(AbstractCellRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(m: CellModel) -> Cell:
        return Cell(
            id=m.id,
            code=m.code,
            max_capacity_volume=float(m.max_capacity_volume or 0),
            current_occupied_volume=float(m.current_occupied_volume or 0),
        )

    async def get_by_id(self, cell_id: int) -> Optional[Cell]:
        m = await self.session.get(CellModel, cell_id)
        return self._to_domain(m) if m else None

    async def list_all(self) -> list[Cell]:
        stmt = select(CellModel).order_by(CellModel.id)
        rows = (await self.session.execute(stmt)).scalars().all()
        return [self._to_domain(m) for m in rows]

    async def add(self, cell: Cell) -> Cell:
        m = CellModel(
            code=cell.code,
            name=cell.code,
            max_capacity_volume=cell.max_capacity_volume,
            current_occupied_volume=cell.current_occupied_volume,
        )
        self.session.add(m)
        await self.session.flush()
        await self.session.refresh(m)
        return self._to_domain(m)

    async def update(self, cell: Cell) -> Cell:
        m = await self.session.get(CellModel, cell.id)
        if not m:
            raise ValueError("Cell not found")
        m.code = cell.code
        m.name = cell.code
        m.max_capacity_volume = cell.max_capacity_volume
        await self.session.flush()
        return self._to_domain(m)

    async def delete(self, cell_id: int) -> None:
        m = await self.session.get(CellModel, cell_id)
        if m:
            await self.session.delete(m)
            await self.session.flush()

    async def save(self, cell: Cell) -> None:
        m = await self.session.get(CellModel, cell.id)
        if not m:
            raise ValueError("Cell not found")
        m.code = cell.code
        m.name = cell.code
        m.max_capacity_volume = cell.max_capacity_volume
        m.current_occupied_volume = cell.current_occupied_volume
        await self.session.flush()


class PostgresStockRepository(AbstractStockRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(m: StockModel) -> Stock:
        return Stock(
            id=m.id,
            item_id=m.item_id or 0,
            cell_id=m.location_id,
            quantity=int(m.quantity or 0),
        )

    async def get_by_item_and_cell(self, item_id: int, cell_id: int) -> Optional[Stock]:
        stmt = select(StockModel).where(
            StockModel.item_id == item_id,
            StockModel.location_id == cell_id,
        )
        m = (await self.session.execute(stmt)).scalars().first()
        return self._to_domain(m) if m else None

    async def list_all(self) -> list[Stock]:
        stmt = select(StockModel).order_by(StockModel.id)
        rows = (await self.session.execute(stmt)).scalars().all()
        return [self._to_domain(m) for m in rows]

    async def list_by_item(self, item_id: int) -> list[Stock]:
        stmt = select(StockModel).where(StockModel.item_id == item_id)
        rows = (await self.session.execute(stmt)).scalars().all()
        return [self._to_domain(m) for m in rows]

    async def save(self, stock: Stock) -> None:
        m = await self.session.get(StockModel, stock.id) if stock.id else None
        if m is None:
            stmt = select(StockModel).where(
                StockModel.item_id == stock.item_id,
                StockModel.location_id == stock.cell_id,
            )
            m = (await self.session.execute(stmt)).scalars().first()

        if m is not None:
            m.quantity = stock.quantity
            await self.session.flush()
            return

        m = StockModel(
            item_id=stock.item_id,
            location_id=stock.cell_id,
            quantity=stock.quantity,
            batch_id=None,
            mol_user_id=None,
        )
        self.session.add(m)
        await self.session.flush()


class PostgresOrderRepository(AbstractOrderRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _to_domain(m: OrderModel) -> Order:
        items = [
            OrderItem(
                item_id=oi.item_id,
                quantity=oi.quantity,
                price=float(oi.price),
            )
            for oi in (m.items or [])
        ]
        return Order(
            id=m.id,
            doc_number=m.doc_number,
            created_at=m.created_at,
            storekeeper_id=m.storekeeper_id,
            status=OrderStatus(m.status),
            items=items,
        )

    async def save(self, order: Order) -> Order:
        m = OrderModel(
            doc_number=order.doc_number,
            created_at=order.created_at,
            storekeeper_id=order.storekeeper_id,
            status=order.status.value,
        )
        for oi in order.items:
            m.items.append(
                OrderItemModel(
                    item_id=oi.item_id,
                    quantity=oi.quantity,
                    price=oi.price,
                )
            )
        self.session.add(m)
        await self.session.flush()
        # await self.session.refresh(m) строка удаляется
        # из-за ошибки при запросе к приемке товаров
        return self._to_domain(m)

    async def list_all(self) -> list[Order]:
        stmt = (
            select(OrderModel)
            .options(selectinload(OrderModel.items))
            .order_by(OrderModel.id)
        )
        rows = (await self.session.execute(stmt)).scalars().unique().all()
        return [self._to_domain(m) for m in rows]

    async def get_by_id(self, order_id: int) -> Optional[Order]:
        stmt = (
            select(OrderModel)
            .options(selectinload(OrderModel.items))
            .where(OrderModel.id == order_id)
        )
        m = (await self.session.execute(stmt)).scalars().first()
        return self._to_domain(m) if m else None
