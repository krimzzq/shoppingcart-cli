"""Демонстрация исправленного кулинарного конвейера из ЛР № 11."""

import logging
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from recipe_cli.analyzers import Recipe
from recipe_cli.decorators import count_calls, log_calls, retry
from recipe_cli.factories import (
    Ingredient, Operation, create_heater, create_marinator,
    create_pipeline, create_slicer,
)
from recipe_cli.pipeline import CookingPipeline

INGREDIENTS = ["курица", "лук", "морковь", "картофель"]
logger = logging.getLogger(__name__)


def demo() -> None:
    operations = [create_slicer(2.0), create_marinator("соевый"),
                  create_heater(180), create_slicer(5.0)]
    result = CookingPipeline(operations).process(INGREDIENTS)
    logger.info("Готовые ингредиенты: %s", ", ".join(result))


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="[%(levelname)s] %(message)s")
    demo()
