from recipe_cli.analyzers import Recipe
from recipe_cli.factories import create_heater, create_slicer


def test_len_counts_ingredients(ingredients):
    assert len(Recipe(ingredients)) == 4


def test_call_updates_ingredients_and_history():
    recipe = Recipe(["лук"])
    recipe(create_slicer(2.0))
    assert recipe.ingredients == ["лук_sliced_2.0mm"]
    assert recipe.history() == ["slicer(2.0mm)"]


def test_str_shows_first_three_ingredients(ingredients):
    assert str(Recipe(ingredients)).splitlines() == [
        "Рецепт:", "  - морковь", "  - лук", "  - перец", "  ... и ещё 1 ингредиентов",
    ]


def test_history_preserves_order_and_returns_copy():
    initial = ["подготовка"]
    recipe = Recipe(["лук"], initial)
    recipe(create_slicer(2.0))
    recipe(create_heater(180))
    recipe.history().clear()
    assert initial == ["подготовка"]
    assert recipe.history() == ["подготовка", "slicer(2.0mm)", "heater(180)"]
