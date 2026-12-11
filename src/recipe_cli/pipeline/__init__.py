"""Последовательное выполнение кулинарных операций."""

import logging
from collections.abc import Iterator

from ..factories import Ingredient, Operation

logger = logging.getLogger(__name__)


class CookingPipeline:
    """Выполняет операции по порядку и возвращает готовые ингредиенты."""

    def __init__(self, operations: list[Operation]):
        self._operations = list(operations)

    def process(self, ingredients: list[Ingredient]) -> list[Ingredient]:
        current = list(ingredients)
        for operation in self:
            current = operation(current)
            name = getattr(operation, "__name__", str(operation))
            logger.debug("[%s] ингредиентов: %d", name, len(current))
        return current

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self) -> Iterator[Operation]:
        return iter(self._operations)
