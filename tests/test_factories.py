"""Проверяет сохранение операций из исходной ЛР № 8."""

import unittest

from shoppingcartcli.factories import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)


class FactoryTests(unittest.TestCase):
    """Проверяет преобразования на коротких списках товаров."""

    def setUp(self) -> None:
        self.items = [
            {"name": "Чай", "category": "Продукты", "price": 250.0},
            {"name": "Тетрадь", "category": "Канцтовары", "price": 90.0},
        ]

    def test_discount_closures_capture_separate_rates(self) -> None:
        self.assertEqual(create_discount_applier(10)(self.items)[0]["price"],
                         225.0)
        self.assertEqual(create_discount_applier(20)(self.items)[0]["price"],
                         200.0)
        self.assertEqual(self.items[0]["price"], 250.0)

    def test_category_exact_match_and_copy(self) -> None:
        result = create_category_filter("Продукты")(self.items)
        self.assertEqual(result, self.items[:1])
        self.assertIsNot(result[0], self.items[0])
        self.assertEqual(create_category_filter("продукты")(self.items), [])

    def test_pipeline_and_tax(self) -> None:
        pipeline = create_pipeline([
            create_category_filter("Продукты"),
            create_discount_applier(10),
            create_tax_calculator(0.2),
        ])
        self.assertEqual(pipeline(self.items), [
            {"name": "Чай", "category": "Продукты", "price": 270.0},
        ])
        self.assertEqual(pipeline([]), [])
        self.assertEqual(create_pipeline([])(self.items), self.items)
