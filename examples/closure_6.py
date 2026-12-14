"""Исправленные сценарии лабораторного задания о корзине покупок."""

import logging
import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from shoppingcartcli import CheckoutPipeline, ShoppingCart
from shoppingcartcli.factories import (
    Item,
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)

ITEMS: list[Item] = [
    {"name": "Ноутбук", "category": "электроника", "price": 1000.0},
    {"name": "Мышка", "category": "электроника", "price": 50.0},
    {"name": "Книга", "category": "канцелярия", "price": 20.0},
    {"name": "Ручка", "category": "канцелярия", "price": 5.0},
    {"name": "Монитор", "category": "электроника", "price": 300.0},
]


def demo() -> None:
    """Показывает результаты семи исправленных сценариев."""
    logger = logging.getLogger(__name__)
    one: list[Item] = [{"name": "Тест", "category": "электроника", "price": 100.0}]
    discount = create_discount_applier(20.0)
    tax = create_tax_calculator(0.2)
    electronics = create_category_filter("электроника")
    checkout = create_pipeline([create_discount_applier(10.0), tax])

    logger.info("Цена после скидки 20%%: %.2f", discount(one)[0]["price"])
    logger.info("Товаров в категории «электроника»: %d", len(electronics(ITEMS)))
    logger.info("Цена после налога 20%%: %.2f", tax(one)[0]["price"])
    logger.info("Цена после скидки 10%% и налога 20%%: %.2f", checkout(one)[0]["price"])
    first, second = ShoppingCart(ITEMS), ShoppingCart(ITEMS)
    first(discount)
    logger.info("История первой корзины: %s. История второй: %s",
                first.history(), second.history())
    logger.info("%s", ShoppingCart(ITEMS))
    result = CheckoutPipeline([discount]).process(ITEMS)
    logger.info("Порядок товаров: %s", ", ".join(item["name"] for item in result))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="[%(levelname)s] %(message)s")
    demo()
