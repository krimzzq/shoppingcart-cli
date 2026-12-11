import json

import pytest

from shoppingcartcli.cli import main


@pytest.fixture
def cart_input(tmp_path, monkeypatch):
    source = tmp_path / "input.json"
    source.write_text(json.dumps([{"name": "Чай", "category": "Продукты", "price": 250}]),
                      encoding="utf-8")
    monkeypatch.setattr("shoppingcartcli.cli.LOG_PATH", tmp_path / "log" / "app.log")
    return source


@pytest.mark.parametrize(
    ("mode", "message"),
    [("analyze", "История: apply_discount"), ("stats", "Общая стоимость, руб.: 225.00")],
)
def test_cart_modes_apply_discount(cart_input, mode, message, capsys):
    assert main(["-i", str(cart_input), "-m", mode, "--percent", "10"]) == 0
    assert message in capsys.readouterr().err


@pytest.mark.parametrize("filename", ["missing.json", "."])
def test_cart_rejects_missing_file_or_directory(cart_input, filename):
    assert main(["-i", str(cart_input.parent / filename)]) == 1


@pytest.mark.parametrize("payload", [b"\xff", b"{}", b"[NaN]", b"[1e999]"])
def test_cart_rejects_bad_encoding_and_json_values(cart_input, payload):
    cart_input.write_bytes(payload)
    assert main(["-i", str(cart_input)]) == 3


@pytest.mark.parametrize("payload", ["[]", '{"mode": "bad"}', '{"percent": 1e999}'])
def test_cart_reports_invalid_config(cart_input, payload):
    config = cart_input.with_name("config.json")
    config.write_text(payload, encoding="utf-8")
    assert main(["-i", str(cart_input), "--config", str(config)]) == 3


def test_cart_rejects_price_overflow_after_tax(cart_input):
    rows = json.loads(cart_input.read_text(encoding="utf-8"))
    rows[0]["price"] = 1e308
    cart_input.write_text(json.dumps(rows), encoding="utf-8")
    assert main(["-i", str(cart_input), "--rate", "1"]) == 3
