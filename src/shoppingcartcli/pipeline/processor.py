"""Последовательное применение операций к товарам."""

import logging
from collections.abc import Callable, Iterable, Iterator

from ..factories import Item, Operation

StepReporter = Callable[[int, str, list[Item]], None]
logger = logging.getLogger(__name__)


class CheckoutPipeline:
    """Выполняет операции и сообщает результат каждого шага."""

    def __init__(self, operations: Iterable[Operation]) -> None:
        """Фиксирует порядок переданных операций."""
        self._operations = list(operations)

    def process(
        self, items: list[Item], *, on_step: StepReporter | None = None
    ) -> list[Item]:
        """Применяет операции по очереди и возвращает итоговый список."""
        for step, operation in enumerate(self, start=1):
            items = operation(items)
            name = operation.__name__
            logger.debug("Шаг %d, %s: %d товаров", step, name, len(items))
            if on_step is not None:
                on_step(step, name, items)
        return items

    def __len__(self) -> int:
        """Возвращает число операций."""
        return len(self._operations)

    def __iter__(self) -> Iterator[Operation]:
        """Позволяет перебрать операции в порядке выполнения."""
        return iter(self._operations)
