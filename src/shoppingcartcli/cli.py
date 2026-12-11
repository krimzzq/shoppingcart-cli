"""Разбор аргументов и запуск операций над корзиной товаров."""

import argparse
import logging
import math
import sys
from io import TextIOWrapper
from pathlib import Path

from . import CheckoutPipeline, ShoppingCart, __version__
from .analyzers import order_total
from .factories import (
    Item,
    Operation,
    create_category_filter,
    create_discount_applier,
    create_tax_calculator,
)
from .fileio import (
    FileError,
    load_data,
    load_settings,
    same_path,
    save_data,
)
from .logger import close_logging, setup_logging

LOG_PATH = Path("data") / "app.log"
logger = logging.getLogger(__name__)
MODES = ("process", "analyze", "stats")
FORMATS = ("json", "csv")


def _finite(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise argparse.ArgumentTypeError("ожидается конечное число")
    return number


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Разбирает параметры командной строки."""
    parser = argparse.ArgumentParser(
        description="Обработка списка товаров из JSON.",
        epilog=(
            "Примеры: %(prog)s -i data/input.json --percent 10 --rate 0.2"
            " | %(prog)s -i data/input.json -m stats"
        ),
    )
    parser.add_argument("-i", "--input", required=True, type=Path,
                        metavar="ПУТЬ", help="входной JSON в UTF-8")
    parser.add_argument("-o", "--output", type=Path, metavar="ПУТЬ",
                        help="файл результата (по умолчанию data/output.*)")
    parser.add_argument("-m", "--mode", choices=MODES,
                        help="режим работы (по умолчанию process)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="показывать сообщения уровня DEBUG")
    parser.add_argument("--category", type=str, metavar="КАТЕГОРИЯ",
                        help="оставить товары указанной категории")
    parser.add_argument("--percent", type=_finite, metavar="ПРОЦЕНТ",
                        help="скидка в процентах, например 10")
    parser.add_argument("--rate", type=_finite, metavar="СТАВКА",
                        help="налог в долях единицы, например 0.2 для 20%%")
    parser.add_argument("--format", choices=FORMATS,
                        help="формат результата (по умолчанию json)")
    parser.add_argument("--config", type=Path, metavar="ПУТЬ",
                        help="JSON с параметрами по умолчанию")
    return parser.parse_args(argv)


def _settings(args: argparse.Namespace) -> None:
    if args.config is not None:
        settings = load_settings(args.config)
        for name, value in settings.items():
            try:
                if name in ("percent", "rate") and type(value) in (int, float):
                    value = _finite(str(value))
                elif not (
                    (name == "mode" and value in MODES)
                    or (name == "format" and value in FORMATS)
                    or (name == "category" and isinstance(value, str))
                ):
                    raise FileError(3, f"Недопустимая настройка: {name!r}.")
            except (ValueError, argparse.ArgumentTypeError) as error:
                message = f"Недопустимая настройка конфига: {name!r}."
                raise FileError(3, message) from error

            if getattr(args, name) is None:
                setattr(args, name, value)

    args.mode = args.mode or "process"
    args.format = args.format or "json"


def _operations(args: argparse.Namespace) -> list[Operation]:
    operations = []
    if args.category is not None:
        operations.append(create_category_filter(args.category))
    if args.percent is not None:
        operations.append(create_discount_applier(args.percent))
    if args.rate is not None:
        operations.append(create_tax_calculator(args.rate))
    return operations


def _guard_path(
    path: Path, protected: list[Path], code: int, message: str
) -> None:
    try:
        overlaps = any(same_path(path, other) for other in protected)
    except (OSError, RuntimeError, ValueError) as error:
        details = f"Не удалось проверить путь {path}: {error}"
        raise FileError(code, details) from error
    if overlaps:
        raise FileError(code, message)


def _process(
    data: list[Item],
    operations: list[Operation],
    args: argparse.Namespace,
) -> None:
    path = args.output or (Path("data") / f"output.{args.format}")
    protected = [args.input, LOG_PATH]
    if args.config is not None:
        protected.append(args.config)
    _guard_path(path, protected, 2, "Результат совпадает с исходным файлом.")

    result = CheckoutPipeline(operations).process(data)
    if any(not math.isfinite(item["price"]) for item in result):
        raise FileError(3, "После преобразования цена вышла за пределы числа.")
    save_data(path, result, args.format)
    logger.info("Сохранён файл: %s (%d товаров)", path, len(result))
    logger.info("К оплате: %.2f руб.", order_total(result))


def _cart(data: list[Item], operations: list[Operation]) -> ShoppingCart:
    cart = ShoppingCart(data)
    for step, operation in enumerate(operations, 1):
        cart(operation)
        logger.debug("Шаг %d, %s: %d товаров", step, operation.__name__, len(cart))
    return cart


def _analyze(cart: ShoppingCart) -> None:
    history = cart.history()
    logger.info("%s", cart)
    logger.info("История: %s", ", ".join(history) or "операций нет")


def _stats(cart: ShoppingCart) -> None:
    statistics = cart.statistics()
    for name, value in statistics.items():
        if "руб." in name:
            logger.info("%s: %.2f", name, value)
        else:
            logger.info("%s: %s", name, value)


def _run(args: argparse.Namespace) -> int:
    logger.info("Запуск shopping-cart-cli %s", __version__)
    code = 0
    try:
        if args.config is not None:
            _guard_path(args.config, [LOG_PATH], 1, "Журнал указан как конфиг.")
        _settings(args)
        logger.debug("Параметры: %s", vars(args))
        _guard_path(args.input, [LOG_PATH], 1, "Журнал указан как вход.")
        data, size, empty = load_data(args.input)
        logger.info("Загружен файл: %s (%d символов, %d товаров)",
                    args.input, size, len(data))
        if empty:
            logger.warning("Файл пуст. Продолжаю с пустой корзиной.")
        operations = _operations(args)
        logger.info("Выбрано операций: %d. Режим: %s", len(operations), args.mode)
        if not operations:
            logger.warning("Операции не заданы. Использую исходную корзину.")

        if args.mode == "process":
            _process(data, operations, args)
        else:
            cart = _cart(data, operations)
            if args.mode == "analyze":
                _analyze(cart)
            else:
                _stats(cart)
    except FileError as error:
        logger.error("%s", error)
        code = error.code
    logger.info("Завершение с кодом %d", code)
    return code


def main(argv: list[str] | None = None) -> int:
    """Запускает утилиту и возвращает целочисленный код завершения."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    args = parse_args(argv)
    try:
        app_logger = setup_logging(LOG_PATH, args.verbose)
    except OSError as error:
        logging.error("Не удалось открыть журнал %s: %s", LOG_PATH, error)
        return 2
    try:
        return _run(args)
    finally:
        close_logging(app_logger)
