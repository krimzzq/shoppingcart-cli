"""Регрессионные проверки семи ошибок из задания для варианта 9."""

import unittest

from examples.closure_3 import (
    INGREDIENTS,
    CookingPipeline,
    Recipe,
    create_heater,
    create_marinator,
    create_pipeline,
    create_slicer,
)


class ClosureThreeTests(unittest.TestCase):
    def test_slicer_appends_thickness(self):
        self.assertEqual(create_slicer(2.0)(["морковь"]), ["морковь_sliced_2.0mm"])

    def test_marinator_updates_every_ingredient(self):
        self.assertEqual(create_marinator("соевый")(["лук", "морковь"]),
                         ["лук_in_соевый", "морковь_in_соевый"])

    def test_heater_uses_celsius(self):
        self.assertEqual(create_heater(180)(["курица"]), ["курица_heated_180C"])

    def test_closure_pipeline_runs_all_steps_in_order(self):
        pipeline = create_pipeline([create_slicer(2.0), create_marinator("соевый"),
                                    create_heater(180), create_slicer(5.0)])
        self.assertEqual(pipeline(["морковь"]),
                         ["морковь_sliced_2.0mm_in_соевый_heated_180C_sliced_5.0mm"])

    def test_recipe_history_is_independent(self):
        first, second = Recipe(INGREDIENTS), Recipe(INGREDIENTS)
        first(create_slicer(2.0))
        self.assertEqual(first.history(), ["slicer(2.0mm)"])
        self.assertEqual(second.history(), [])

    def test_recipe_preview_shows_only_first_three_ingredients(self):
        lines = str(Recipe(INGREDIENTS)).splitlines()
        self.assertEqual(lines[1:4], ["  - курица", "  - лук", "  - морковь"])
        self.assertEqual(lines[4:], ["  ... и ещё 1 ингредиентов"])

    def test_class_pipeline_returns_processed_list(self):
        pipeline = CookingPipeline([create_heater(180)])
        self.assertEqual(pipeline.process(["курица"]), ["курица_heated_180C"])
