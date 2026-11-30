"""Проверяет историю, вывод и сводку корзины."""

import unittest

from shoppingcartcli.analyzers import ShoppingCart, order_total
from shoppingcartcli.factories import (
    create_category_filter,
    create_tax_calculator,
)


class ShoppingCartTests(unittest.TestCase):
    """Проверяет интерфейс класса и итог заказа."""

    def test_history_and_representation(self) -> None:
        items = [{"name": "Чай", "category": "Продукты", "price": 250}]
        cart = ShoppingCart(items)
        cart(create_category_filter("Продукты"))
        cart(create_tax_calculator(0.2))
        self.assertEqual(len(cart), 1)
        self.assertEqual(str(cart), "Корзина (1 шт.): Чай — 300.00 руб.")
        self.assertEqual(cart.history(), ["filter_category", "add_tax"])
        cart.history().clear()
        self.assertEqual(len(cart.history()), 2)
        self.assertEqual(items[0]["price"], 250)

    def test_only_first_three_items_are_shown(self) -> None:
        cart = ShoppingCart([
            {"name": name, "category": "Продукты", "price": 10}
            for name in ["Чай", "Кофе", "Рис", "Печенье"]
        ])
        self.assertIn("Рис", str(cart))
        self.assertNotIn("Печенье", str(cart))
        self.assertTrue(str(cart).endswith("..."))

    def test_order_total_and_statistics(self) -> None:
        items = [
            {"name": "Чай", "category": "Продукты", "price": 10.126},
            {"name": "Кофе", "category": "Продукты", "price": 20},
        ]
        self.assertEqual(order_total(items), 30.13)
        stats = ShoppingCart(items).statistics()
        self.assertEqual(list(stats.values()), [2, 1, 30.13, 10.126, 20])
        self.assertEqual(list(ShoppingCart([]).statistics().values()), [0] * 5)
