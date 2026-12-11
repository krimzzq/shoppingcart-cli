"""Логирование, подсчёт вызовов и повторные попытки."""

import logging
from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, Protocol, TypeVar, cast

P = ParamSpec("P")
R = TypeVar("R")
R_co = TypeVar("R_co", covariant=True)
logger = logging.getLogger(__name__)


class CountedCallable(Protocol[P, R_co]):
    """Функция с доступным счётчиком попыток вызова."""

    call_count: int

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co:
        """Выполняет исходную функцию."""


def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    """Записывает имя, аргументы, результат вызова или текст исключения."""
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        logger.debug("Вызов %s: args=%r, kwargs=%r", func.__name__, args, kwargs)
        try:
            result = func(*args, **kwargs)
        except Exception as error:
            logger.debug("Ошибка %s: %s", func.__name__, error)
            raise
        logger.debug("Результат: %r", result)
        return result

    return wrapper


def count_calls(func: Callable[P, R]) -> CountedCallable[P, R]:
    """Считает все вызовы, включая те, которые завершились исключением."""
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        counted.call_count += 1
        return func(*args, **kwargs)

    counted = cast(CountedCallable[P, R], wrapper)
    counted.call_count = 0
    return counted


def retry(
    times: int = 3,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """Пробует вызвать функцию до times раз и пробрасывает последнюю ошибку."""
    if times < 1:
        raise ValueError("Число попыток должно быть положительным")

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for _ in range(times - 1):
                try:
                    return func(*args, **kwargs)
                except Exception:
                    continue
            return func(*args, **kwargs)

        return wrapper

    return decorator
