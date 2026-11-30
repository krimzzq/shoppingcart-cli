"""Корзина товаров с историей и сводной статистикой."""

from ..factories import Item, Operation


def order_total(products: list[Item]) -> int | float:
    """Суммирует цены и округляет итог до двух знаков."""
    return round(sum(item["price"] for item in products), 2)


class ShoppingCart:
    """Хранит копии товаров и историю применённых операций."""

    def __init__(self, items: list[Item]) -> None:
        """Копирует словарь каждого товара."""
        self._items = [item.copy() for item in items]
        self._history: list[str] = []

    def __call__(self, operation: Operation) -> None:
        """Меняет содержимое корзины и сохраняет имя операции."""
        self._items = operation(self._items)
        self._history.append(operation.__name__)

    def __len__(self) -> int:
        """Возвращает число товаров в корзине."""
        return len(self._items)

    def __str__(self) -> str:
        """Показывает количество товаров и первые три позиции с ценами."""
        preview = [
            f"{item['name']} — {item['price']:.2f} руб."
            for item in self._items[:3]
        ]
        if len(self) > 3:
            preview.append("...")
        return f"Корзина ({len(self)} шт.): " + (", ".join(preview) or "пусто")

    def history(self) -> list[str]:
        """Возвращает копию истории операций."""
        return self._history.copy()

    def statistics(self) -> dict[str, int | float]:
        """Подсчитывает позиции, категории, итог, минимум и максимум цен."""
        prices = [item["price"] for item in self._items]
        return {
            "Количество товаров": len(self),
            "Количество категорий": len({i["category"] for i in self._items}),
            "Общая стоимость, руб.": order_total(self._items),
            "Минимальная цена, руб.": min(prices, default=0),
            "Максимальная цена, руб.": max(prices, default=0),
        }
