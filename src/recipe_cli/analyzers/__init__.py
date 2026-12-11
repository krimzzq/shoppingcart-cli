"""Анализатор ингредиентов рецепта."""

from ..factories import Ingredient, Operation


class Recipe:
    """Хранит ингредиенты и историю операций рецепта."""

    def __init__(
        self, ingredients: list[Ingredient], history: list[str] | None = None,
    ):
        self._ingredients = list(ingredients)
        self._history = [] if history is None else list(history)

    def __call__(self, operation: Operation) -> None:
        self._ingredients = operation(self._ingredients)
        self._history.append(getattr(operation, "__name__", str(operation)))

    def __len__(self) -> int:
        return len(self._ingredients)

    def __str__(self) -> str:
        preview = self._ingredients[:3]
        lines = ["Рецепт:", *(f"  - {ing}" for ing in preview)]
        if len(self._ingredients) > 3:
            lines.append(f"  ... и ещё {len(self._ingredients) - 3} ингредиентов")
        return "\n".join(lines)

    def history(self) -> list[str]:
        return list(self._history)

    @property
    def ingredients(self) -> list[Ingredient]:
        return list(self._ingredients)
