"""Проверяет порядок шагов и наблюдение за результатом конвейера."""

import unittest

from shoppingcartcli.factories import (
    create_discount_applier,
    create_tax_calculator,
)
from shoppingcartcli.pipeline import CheckoutPipeline


class CheckoutPipelineTests(unittest.TestCase):
    """Проверяет интерфейс и промежуточный вывод."""

    def setUp(self) -> None:
        self.items = [{"name": "Чай", "category": "Продукты", "price": 250}]

    def test_steps_and_final_result(self) -> None:
        operations = [create_discount_applier(10), create_tax_calculator(0.2)]
        pipeline = CheckoutPipeline(operations)
        with self.assertLogs("shoppingcartcli.pipeline.processor", "DEBUG") as logs:
            result = pipeline.process(self.items)
        self.assertEqual(result[0]["price"], 270.0)
        self.assertEqual(len(pipeline), 2)
        self.assertEqual(list(pipeline), operations)
        self.assertIn("Шаг 1, apply_discount:", logs.output[0])
        self.assertIn("Шаг 2, add_tax:", logs.output[1])

    def test_step_callback(self) -> None:
        steps = []
        pipeline = CheckoutPipeline([create_tax_calculator(0.2)])
        pipeline.process(self.items, on_step=lambda *step: steps.append(step))
        step_number, operation, items = steps[0]
        self.assertEqual((step_number, operation), (1, "add_tax"))
        self.assertEqual(items[0]["price"], 300.0)

    def test_empty_pipeline_leaves_input_as_is(self) -> None:
        self.assertIs(CheckoutPipeline([]).process(self.items), self.items)
