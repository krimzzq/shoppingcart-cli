"""Разбор аргументов и запуск операций над корзиной товаров."""

import argparse
import math
import sys
from collections.abc import Callable
from io import TextIOWrapper
from pathlib import Path
from typing import TextIO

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
    write_log,
)

LOG_PATH = Path("data") / "app.log"
Log = Callable[[str, str], None]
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
                        help="показывать промежуточные результаты")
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


def _warn(log: Log, message: str) -> None:
    print(f"Предупреждение: {message}", file=sys.stderr)
    log("WARNING", message)


def _process(
    data: list[Item],
    operations: list[Operation],
    args: argparse.Namespace,
    log: Log,
) -> None:
    path = args.output or (Path("data") / f"output.{args.format}")
    protected = [args.input, LOG_PATH]
    if args.config is not None:
        protected.append(args.config)
    _guard_path(path, protected, 2, "Результат совпадает с исходным файлом.")

    def report(step: int, name: str, items: list[Item]) -> None:
        log("INFO", f"Шаг {step}, {name}: {len(items)} товаров")
        if args.verbose:
            print(f"Шаг {step}, {name}: {items}")

    result = CheckoutPipeline(operations).process(data, on_step=report)
    if any(not math.isfinite(item["price"]) for item in result):
        raise FileError(3, "После преобразования цена вышла за пределы числа.")
    save_data(path, result, args.format)
    log("INFO", f"Сохранён файл: {path} ({len(result)} товаров)")
    print(f"Сохранено в {path} ({len(result)} товаров).")
    print(f"К оплате: {order_total(result):.2f} руб.")


def _cart(
    data: list[Item], operations: list[Operation], verbose: bool, log: Log
) -> ShoppingCart:
    cart = ShoppingCart(data)
    for step, operation in enumerate(operations, 1):
        cart(operation)
        name = operation.__name__
        log("INFO", f"Шаг {step}, {name}: {len(cart)} товаров")
        if verbose:
            print(f"Шаг {step}, {name}: {cart}")
    return cart


def _analyze(cart: ShoppingCart, log: Log) -> None:
    history = cart.history()
    print(cart)
    print("История: " + (", ".join(history) or "операций нет"))
    log("INFO", f"Выведена история корзины ({len(history)} операций)")


def _stats(cart: ShoppingCart, log: Log) -> None:
    statistics = cart.statistics()
    for name, value in statistics.items():
        print(f"{name}: {value:.2f}" if "руб." in name else f"{name}: {value}")
    log("INFO", f"Выведена статистика ({len(statistics)} показателей)")


def _run(args: argparse.Namespace, stream: TextIO) -> int:
    def log(level: str, message: str) -> None:
        write_log(stream, level, message)

    log("INFO", f"Запуск shopping-cart-cli {__version__}")
    log("INFO", f"Аргументы: {vars(args)}")
    code = 0
    try:
        if args.config is not None:
            _guard_path(args.config, [LOG_PATH], 1, "Журнал указан как конфиг.")
        _settings(args)
        if args.verbose:
            print(f"Режим: {args.mode}. Вход: {args.input}")
            print(f"Параметры: {vars(args)}")
        _guard_path(args.input, [LOG_PATH], 1, "Журнал указан как вход.")
        data, size, empty = load_data(args.input)
        volume = f"{size} символов, {len(data)} товаров"
        log("INFO", f"Загружен файл: {args.input} ({volume})")
        if empty:
            _warn(log, "Файл пуст. Продолжаю с пустой корзиной.")
        operations = _operations(args)
        log("INFO", f"Выбрано операций: {len(operations)}. Режим: {args.mode}")
        if not operations:
            _warn(log, "Операции не заданы. Использую исходную корзину.")

        if args.mode == "process":
            _process(data, operations, args, log)
        else:
            cart = _cart(data, operations, args.verbose, log)
            if args.mode == "analyze":
                _analyze(cart, log)
            else:
                _stats(cart, log)
    except FileError as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        log("ERROR", str(error))
        code = error.code
    log("INFO", f"Завершение с кодом {code}")
    return code


def main(argv: list[str] | None = None) -> int:
    """Запускает утилиту и возвращает целочисленный код завершения."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    args = parse_args(argv)
    try:
        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_PATH.open("a", encoding="utf-8",
                           errors="backslashreplace") as stream:
            return _run(args, stream)
    except OSError as error:
        message = f"Не удалось записать журнал {LOG_PATH}: {error}"
        print(message, file=sys.stderr)
        return 2
