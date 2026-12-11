import pytest


@pytest.fixture
def ingredients() -> list[str]:
    return ["морковь", "лук", "перец", "курица"]
