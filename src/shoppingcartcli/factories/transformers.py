"""Замыкания для фильтрации, скидки и налога из ЛР № 8."""

from collections.abc import Callable, Iterable
from typing import TypedDict


class Item(TypedDict):
    """Поля товара, используемые конвейером."""

    name: str
    category: str
    price: int | float


Operation = Callable[[list[Item]], list[Item]]


def create_discount_applier(percent: float) -> Operation:
    """Возвращает операцию применения скидки в процентах."""
    def apply_discount(items: list[Item]) -> list[Item]:
        return [
            {**item, "price": item["price"] * (1 - percent / 100)}
            for item in items
        ]

    return apply_discount


def create_category_filter(category: str) -> Operation:
    """Возвращает фильтр с точным совпадением категории."""
    def filter_category(items: list[Item]) -> list[Item]:
        return [item.copy() for item in items if item["category"] == category]

    return filter_category


def create_tax_calculator(rate: float) -> Operation:
    """Возвращает операцию начисления налога по ставке в долях единицы."""
    def add_tax(items: list[Item]) -> list[Item]:
        return [
            {**item, "price": item["price"] * (1 + rate)}
            for item in items
        ]

    return add_tax


def create_pipeline(operations: Iterable[Operation]) -> Operation:
    """Фиксирует и последовательно применяет список операций."""
    steps = tuple(operations)

    def run_pipeline(items: list[Item]) -> list[Item]:
        for operation in steps:
            items = operation(items)
        return items

    return run_pipeline
