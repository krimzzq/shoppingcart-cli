import pytest

from recipe_cli.factories import create_heater, create_marinator, create_slicer
from recipe_cli.pipeline import CookingPipeline


@pytest.fixture
def operations():
    return [create_slicer(2.0), create_marinator("соевый"), create_heater(180)]


def test_process_applies_steps_in_order_without_mutating_input(operations):
    ingredients = ["лук"]
    result = CookingPipeline(operations).process(ingredients)
    assert result == ["лук_sliced_2.0mm_in_соевый_heated_180C"]
    assert ingredients == ["лук"]


def test_len_counts_steps(operations):
    assert len(CookingPipeline(operations)) == 3


def test_iter_yields_original_operations_in_order(operations):
    assert list(CookingPipeline(operations)) == operations
