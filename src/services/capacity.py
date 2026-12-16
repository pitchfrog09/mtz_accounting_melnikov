# src/services/capacity.py
from src.domain.interfaces import AbstractCellRepository, AbstractItemRepository
from src.domain.exceptions import ItemNotFoundError, InsufficientCellCapacityError


class CheckCellCapacityService:
    def __init__(self, cell_repo: AbstractCellRepository, item_repo: AbstractItemRepository):
        self.cell_repo = cell_repo
        self.item_repo = item_repo

    def execute(self, cell_id: int, item_id: int, quantity: int) -> bool:
        item = self.item_repo.get_by_id(item_id)
        if not item:
            raise ItemNotFoundError(f"Товар с ID={item_id} не найден в справочнике!")

        cell = self.cell_repo.get_by_id(cell_id)
        if not cell:
            raise ValueError(f"Ячейка с ID={cell_id} не найдена!")

        required_volume = item.volume_per_unit * quantity

        if not cell.can_accommodate(required_volume):
            free_space = cell.max_capacity_volume - cell.current_occupied_volume
            raise InsufficientCellCapacityError(
                f"Недостаточно места! Требуется {required_volume} м3, а свободно всего {free_space} м3."
            )
        return True