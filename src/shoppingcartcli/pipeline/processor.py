"""Последовательное применение операций к товарам."""

from collections.abc import Callable, Iterable, Iterator

from ..factories import Item, Operation

StepReporter = Callable[[int, str, list[Item]], None]


def _print_step(step: int, name: str, items: list[Item]) -> None:
    print(f"Шаг {step}, {name}: {items}")


class CheckoutPipeline:
    """Выполняет операции и сообщает результат каждого шага."""

    def __init__(self, operations: Iterable[Operation]) -> None:
        """Фиксирует порядок переданных операций."""
        self._operations = list(operations)

    def process(
        self, items: list[Item], *, on_step: StepReporter = _print_step
    ) -> list[Item]:
        """Применяет операции по очереди и возвращает итоговый список."""
        for step, operation in enumerate(self, start=1):
            items = operation(items)
            on_step(step, operation.__name__, items)
        return items

    def __len__(self) -> int:
        """Возвращает число операций."""
        return len(self._operations)

    def __iter__(self) -> Iterator[Operation]:
        """Позволяет перебрать операции в порядке выполнения."""
        return iter(self._operations)
