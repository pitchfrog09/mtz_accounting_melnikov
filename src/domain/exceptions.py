# src/domain/exceptions.py
class DomainException(Exception):
    """Базовый класс для всех ошибок нашего бизнеса."""

    pass


class InsufficientCellCapacityError(DomainException):
    """Вызывается, когда в ячейку пытаются положить больше, чем влезает."""

    pass


class ItemNotFoundError(DomainException):
    """Вызывается, когда товар с указанным ID не найден."""

    pass


class InvalidQuantityError(DomainException):
    """Вызывается при недопустимом количестве товара."""

    pass
