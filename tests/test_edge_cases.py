import pytest

from shoppingcartcli import CheckoutPipeline, ShoppingCart
from shoppingcartcli.cli import parse_args
from shoppingcartcli.decorators import retry
from shoppingcartcli.factories import (
    create_category_filter,
    create_discount_applier,
    create_tax_calculator,
)
from shoppingcartcli.fileio import FileError, save_data


@pytest.mark.parametrize(
    "operation",
    [create_category_filter("Продукты"), create_discount_applier(10), create_tax_calculator(0.2)],
)
def test_empty_input(operation):
    assert CheckoutPipeline([operation]).process([]) == []


def test_single_product_matching_category(products):
    cart = ShoppingCart(products[:1])
    cart(create_category_filter("Продукты"))
    assert len(cart) == 1
    assert cart.statistics()["Общая стоимость, руб."] == 100.0


@pytest.mark.parametrize("times", [0, -1])
def test_retry_rejects_nonpositive_attempt_counts(times):
    with pytest.raises(ValueError, match="Число попыток"):
        retry(times=times)


@pytest.mark.parametrize("value", ["nan", "inf", "-inf"])
def test_cli_rejects_nonfinite_percent(value):
    with pytest.raises(SystemExit) as error:
        parse_args(["-i", "input.json", f"--percent={value}"])
    assert error.value.code == 2


def test_failed_replace_preserves_the_previous_result(tmp_path, products):
    destination = tmp_path / "output.json"
    destination.mkdir()
    existing = destination / "keep.txt"
    existing.write_text("старый результат", encoding="utf-8")

    with pytest.raises(FileError, match="Не удалось записать") as error:
        save_data(destination, products, "json")

    assert error.value.code == 2
    assert existing.read_text(encoding="utf-8") == "старый результат"
    assert list(tmp_path.iterdir()) == [destination]
