"""Проверяет сохранение операций из исходной ЛР № 8."""

import unittest

import pytest

from shoppingcartcli.factories import (
    create_category_filter,
    create_discount_applier,
    create_pipeline,
    create_tax_calculator,
)


@pytest.mark.parametrize(
    ("percent", "expected"), [(0, [100, 50]), (20, [80, 40]), (100, [0, 0])],
)
def test_discount_values(products, percent, expected):
    assert [item["price"] for item in create_discount_applier(percent)(products)] == expected


@pytest.mark.parametrize(
    ("rate", "expected"), [(0, [100, 50]), (0.2, [120, 60]), (1, [200, 100])],
)
def test_tax_values(products, rate, expected):
    assert [item["price"] for item in create_tax_calculator(rate)(products)] == expected


@pytest.mark.parametrize(
    ("category", "names"), [
        ("Продукты", ["Чай"]),
        ("Канцтовары", ["Тетрадь"]),
        ("продукты", []),
    ],
)
def test_category_values(products, category, names):
    assert [item["name"] for item in create_category_filter(category)(products)] == names


def test_factory_pipeline_passes_result_to_next_operation(products):
    def only_at_full_price(items):
        return [item for item in items if item["price"] == 100]

    pipeline = create_pipeline([only_at_full_price, create_discount_applier(20)])
    assert pipeline(products) == [{**products[0], "price": 80.0}]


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
