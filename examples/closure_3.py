"""Исправленный кулинарный конвейер. ЛР № 11, вариант 9 (Closure_3)."""

import logging
from functools import wraps
from typing import Callable

Ingredient = str
Operation = Callable[[list[Ingredient]], list[Ingredient]]
INGREDIENTS = ["курица", "лук", "морковь", "картофель"]
logger = logging.getLogger(__name__)


def create_slicer(thickness: float) -> Operation:
    """Создаёт операцию нарезки всех ингредиентов."""
    def slicer(ingredients: list[Ingredient]) -> list[Ingredient]:
        return [f"{ing}_sliced_{thickness}mm" for ing in ingredients]

    slicer.__name__ = f"slicer({thickness}mm)"
    return slicer


def create_marinator(sauce: str) -> Operation:
    """Создаёт операцию маринования всех ингредиентов."""
    def marinator(ingredients: list[Ingredient]) -> list[Ingredient]:
        return [f"{ing}_in_{sauce}" for ing in ingredients]

    marinator.__name__ = f"marinator('{sauce}')"
    return marinator


def create_heater(temperature: int) -> Operation:
    """Создаёт операцию нагрева до заданной температуры в градусах Цельсия."""
    def heater(ingredients: list[Ingredient]) -> list[Ingredient]:
        return [f"{ing}_heated_{temperature}C" for ing in ingredients]

    heater.__name__ = f"heater({temperature})"
    return heater


def create_pipeline(operations: list[Operation]) -> Operation:
    """Создаёт замыкание, выполняющее все операции слева направо."""
    def pipeline(ingredients: list[Ingredient]) -> list[Ingredient]:
        result = ingredients
        for operation in operations:
            result = operation(result)
        return result

    return pipeline


def log_calls(func: Callable) -> Callable:
    """Записывает аргументы и результат вызова."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        logger.debug("%s(args=%r, kwargs=%r) -> %r",
                     func.__name__, args, kwargs, result)
        return result

    return wrapper


def count_calls(func: Callable) -> Callable:
    """Считает вызовы функции, включая завершившиеся исключением."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)

    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Повторяет вызов до times раз и пробрасывает последнее исключение."""
    if times < 1:
        raise ValueError("Число попыток должно быть положительным")

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as error:
                    logger.debug("Попытка %d/%d не удалась: %s", attempt, times,
                                 error)
                    if attempt == times:
                        raise

        return wrapper

    return decorator


class Recipe:
    """Хранит ингредиенты и историю операций рецепта."""

    def __init__(
        self, ingredients: list[Ingredient], history: list[str] | None = None,
    ):
        self._ingredients = list(ingredients)
        self._history = [] if history is None else list(history)

    def __call__(self, operation: Operation) -> None:
        self._ingredients = operation(self._ingredients)
        self._history.append(getattr(operation, "__name__", str(operation)))

    def __len__(self) -> int:
        return len(self._ingredients)

    def __str__(self) -> str:
        preview = self._ingredients[:3]
        lines = ["Рецепт:", *(f"  - {ing}" for ing in preview)]
        if len(self._ingredients) > 3:
            lines.append(f"  ... и ещё {len(self._ingredients) - 3} ингредиентов")
        return "\n".join(lines)

    def history(self) -> list[str]:
        return list(self._history)

    @property
    def ingredients(self) -> list[Ingredient]:
        return list(self._ingredients)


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

    def __iter__(self):
        return iter(self._operations)


def demo() -> None:
    operations = [create_slicer(2.0), create_marinator("соевый"),
                  create_heater(180), create_slicer(5.0)]
    result = CookingPipeline(operations).process(INGREDIENTS)
    logger.info("Готовые ингредиенты: %s", ", ".join(result))


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="[%(levelname)s] %(message)s")
    demo()
