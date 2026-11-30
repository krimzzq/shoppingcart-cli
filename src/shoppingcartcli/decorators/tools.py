"""Логирование, подсчёт вызовов и повторные попытки."""

from collections.abc import Callable
from functools import wraps
from typing import ParamSpec, Protocol, TypeVar, cast

P = ParamSpec("P")
R = TypeVar("R")
R_co = TypeVar("R_co", covariant=True)


class CountedCallable(Protocol[P, R_co]):
    """Функция с доступным счётчиком попыток вызова."""

    call_count: int

    def __call__(self, *args: P.args, **kwargs: P.kwargs) -> R_co:
        """Выполняет исходную функцию."""


def log_calls(func: Callable[P, R]) -> Callable[P, R]:
    """Печатает имя, аргументы и результат вызова или текст исключения."""
    @wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"[LOG] Вызов {func.__name__}: args={args!r}, kwargs={kwargs!r}")
        try:
            result = func(*args, **kwargs)
        except Exception as error:
            print(f"[LOG] Ошибка: {error}")
            raise
        print(f"[LOG] Результат: {result!r}")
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
