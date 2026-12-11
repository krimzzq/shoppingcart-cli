"""Фабрики замыканий для обработки ингредиентов."""

from collections.abc import Callable

Ingredient = str
Operation = Callable[[list[Ingredient]], list[Ingredient]]


def create_slicer(thickness: float) -> Operation:
    """Создаёт операцию нарезки всех ингредиентов."""
    def slicer(ingredients: list[Ingredient]) -> list[Ingredient]:
        return [f"{ing}_sliced_{thickness}mm" for ing in ingredients]

    slicer.__name__ = f"slicer({thickness}mm)"
    return slicer


def create_marinator(sauce: str) -> Operation:
    """Создаёт операцию маринования всех ингредиентов."""
    def marinator(ingredients: list[Ingredient]) -> list[Ingredient]:
        return [f"{ing}_in_{sauce}" for ing in ingredients]

    marinator.__name__ = f"marinator('{sauce}')"
    return marinator


def create_heater(temperature: int) -> Operation:
    """Создаёт операцию нагрева до заданной температуры в градусах Цельсия."""
    def heater(ingredients: list[Ingredient]) -> list[Ingredient]:
        return [f"{ing}_heated_{temperature}C" for ing in ingredients]

    heater.__name__ = f"heater({temperature})"
    return heater


def create_pipeline(operations: list[Operation]) -> Operation:
    """Создаёт замыкание, выполняющее все операции слева направо."""
    def pipeline(ingredients: list[Ingredient]) -> list[Ingredient]:
        result = ingredients
        for operation in operations:
            result = operation(result)
        return result

    return pipeline
