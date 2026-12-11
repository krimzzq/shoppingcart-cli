import math

import pytest

from recipe_cli.cli import _positive_thickness
from recipe_cli.decorators import retry
from recipe_cli.factories import create_heater, create_pipeline
from recipe_cli.pipeline import CookingPipeline


def test_empty_input_stays_empty_through_pipeline():
    assert CookingPipeline([create_heater(180)]).process([]) == []


def test_empty_pipeline_leaves_single_ingredient_intact():
    assert create_pipeline([])(["лук"]) == ["лук"]


def test_smallest_positive_float_is_valid_thickness():
    assert _positive_thickness(str(math.ulp(0.0))) == math.ulp(0.0)


@pytest.mark.parametrize("times", [0, -1])
def test_retry_rejects_nonpositive_attempt_counts(times):
    with pytest.raises(ValueError, match="Число попыток"):
        retry(times=times)
