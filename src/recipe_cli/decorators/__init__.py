"""Декораторы кулинарных операций."""

import logging
from collections.abc import Callable
from functools import wraps

logger = logging.getLogger(__name__)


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
