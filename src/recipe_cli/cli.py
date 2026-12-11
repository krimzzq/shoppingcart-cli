"""Командная строка кулинарного конвейера."""

import argparse
import json
import logging
import math
import sys
from io import TextIOWrapper
from pathlib import Path

from shoppingcartcli.logger import close_logging, setup_logging

from .analyzers import Recipe
from .factories import Operation, create_heater, create_marinator, create_slicer
from .pipeline import CookingPipeline

LOG_PATH = Path("data") / "recipe.log"
logger = logging.getLogger(__name__)


def _positive_thickness(value: str) -> float:
    thickness = float(value)
    if not math.isfinite(thickness) or thickness <= 0:
        raise argparse.ArgumentTypeError("толщина должна быть положительным числом")
    return thickness


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Кулинарный конвейер Closure_3.")
    parser.add_argument("-i", "--input", required=True, type=Path,
                        help="входной JSON-массив строк в UTF-8")
    parser.add_argument("-m", "--mode", choices=("process", "analyze", "stats"),
                        default="process", help="режим (по умолчанию process)")
    parser.add_argument("--thickness", type=_positive_thickness,
                        help="толщина нарезки в миллиметрах")
    parser.add_argument("--sauce", help="название соуса")
    parser.add_argument("--temperature", type=int,
                        help="температура нагрева в градусах Цельсия")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="показывать сообщения DEBUG")
    return parser.parse_args(argv)


def _operations(args: argparse.Namespace) -> list[Operation]:
    operations = []
    if args.thickness is not None:
        operations.append(create_slicer(args.thickness))
    if args.sauce is not None:
        operations.append(create_marinator(args.sauce))
    if args.temperature is not None:
        operations.append(create_heater(args.temperature))
    return operations


def _read_ingredients(path: Path) -> list[str]:
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(data, list) or not all(isinstance(item, str) for item in data):
        raise ValueError("ожидается JSON-массив строк")
    return data


def _run(args: argparse.Namespace) -> int:
    try:
        ingredients = _read_ingredients(args.input)
    except OSError as error:
        logger.error("Не удалось прочитать %s: %s", args.input, error)
        return 1
    except ValueError as error:
        logger.error("Некорректный входной файл %s: %s", args.input, error)
        return 3

    operations = _operations(args)
    logger.info("Загружено ингредиентов: %d. Режим: %s", len(ingredients), args.mode)
    if not ingredients:
        logger.warning("Список ингредиентов пуст.")

    if args.mode == "analyze":
        recipe = Recipe(ingredients)
        for operation in operations:
            recipe(operation)
        result = f"{recipe}\nИстория: {', '.join(recipe.history()) or 'операций нет'}"
    else:
        processed = CookingPipeline(operations).process(ingredients)
        data = (processed if args.mode == "process" else
                {"ingredients": len(processed), "operations": len(operations)})
        result = json.dumps(data, ensure_ascii=False)
    sys.stdout.write(result + "\n")
    return 0


def main(argv: list[str] | None = None) -> int:
    """Запускает обработку и возвращает код завершения."""
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
    args = _parse_args(argv)
    try:
        app_logger = setup_logging(LOG_PATH, args.verbose, logger_name="recipe_cli")
    except OSError as error:
        logging.error("Не удалось открыть журнал %s: %s", LOG_PATH, error)
        return 2
    try:
        return _run(args)
    finally:
        close_logging(app_logger)
