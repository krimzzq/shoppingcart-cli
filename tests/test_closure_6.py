"""Регрессионные проверки семи ошибок учебного скрипта Closure_6."""

import unittest

from examples.closure_6 import ITEMS
from shoppingcartcli import CheckoutPipeline, ShoppingCart
from shoppingcartcli.factories import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)


class ClosureSixTests(unittest.TestCase):
    def setUp(self):
        self.item = {"name": "Тест", "category": "электроника", "price": 100.0}

    def test_discount_reduces_price(self):
        self.assertAlmostEqual(create_discount_applier(20)([self.item])[0]["price"], 80.0)

    def test_category_filter_uses_category_key(self):
        filtered = create_category_filter("электроника")(ITEMS)
        self.assertEqual([item["name"] for item in filtered], ["Ноутбук", "Мышка", "Монитор"])

    def test_tax_is_relative_to_price(self):
        self.assertAlmostEqual(create_tax_calculator(0.2)([self.item])[0]["price"], 120.0)

    def test_factory_pipeline_applies_each_step_once(self):
        pipeline = create_pipeline([create_discount_applier(10), create_tax_calculator(0.2)])
        self.assertAlmostEqual(pipeline([self.item])[0]["price"], 108.0)

    def test_carts_do_not_share_history(self):
        first, second = ShoppingCart(ITEMS), ShoppingCart(ITEMS)
        first(create_discount_applier(20))
        self.assertEqual(first.history(), ["apply_discount"])
        self.assertEqual(second.history(), [])

    def test_cart_preview_shows_only_first_three_products(self):
        preview = str(ShoppingCart(ITEMS))
        for name in ("Ноутбук", "Мышка", "Книга"):
            self.assertIn(name, preview)
        for name in ("Ручка", "Монитор"):
            self.assertNotIn(name, preview)

    def test_checkout_pipeline_preserves_input_order(self):
        expected = [item["name"] for item in ITEMS]
        result = CheckoutPipeline([create_discount_applier(10)]).process(ITEMS)
        self.assertEqual([item["name"] for item in result], expected)
