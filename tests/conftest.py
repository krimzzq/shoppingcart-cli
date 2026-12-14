import pytest

from shoppingcartcli.factories import Item


@pytest.fixture
def products() -> list[Item]:
    return [
        {"name": "Чай", "category": "Продукты", "price": 100.0},
        {"name": "Тетрадь", "category": "Канцтовары", "price": 50.0},
    ]
