import pytest

from recipe_cli.factories import (
    create_heater,
    create_marinator,
    create_pipeline,
    create_slicer,
)


@pytest.mark.parametrize(
    ("thickness", "first"),
    [(0.01, "морковь_sliced_0.01mm"), (2.0, "морковь_sliced_2.0mm"),
     (5.5, "морковь_sliced_5.5mm")],
)
def test_slicer_appends_thickness(ingredients, thickness, first):
    sliced = create_slicer(thickness)(ingredients)
    assert sliced == [first, *(f"{item}_sliced_{thickness}mm" for item in ingredients[1:])]


@pytest.mark.parametrize("sauce", ["соевый", "барбекю", "острый соус"])
def test_marinator_applies_to_every_ingredient(ingredients, sauce):
    assert create_marinator(sauce)(ingredients) == [
        f"{item}_in_{sauce}" for item in ingredients
    ]


@pytest.mark.parametrize("temperature", [0, 100, 180])
def test_heater_records_celsius(ingredients, temperature):
    assert create_heater(temperature)(ingredients) == [
        f"{item}_heated_{temperature}C" for item in ingredients
    ]


@pytest.mark.parametrize(
    "operation", [create_slicer(2.0), create_marinator("соевый"), create_heater(180)],
)
def test_operation_handles_empty_list(operation):
    assert operation([]) == []


def test_closures_keep_their_own_parameters():
    thin, thick = create_slicer(1.0), create_slicer(4.0)
    assert [thin(["лук"]), thick(["лук"]), thin(["лук"])] == [
        ["лук_sliced_1.0mm"], ["лук_sliced_4.0mm"], ["лук_sliced_1.0mm"],
    ]


def test_factory_pipeline_applies_operations_in_order():
    process = create_pipeline([create_slicer(2.0), create_marinator("соевый"),
                               create_heater(180), create_slicer(5.0)])
    assert process(["лук"]) == ["лук_sliced_2.0mm_in_соевый_heated_180C_sliced_5.0mm"]
