import logging

import pytest

from recipe_cli.decorators import count_calls, log_calls, retry


def test_log_calls_records_arguments_and_result(caplog, monkeypatch):
    monkeypatch.setattr(logging.getLogger("recipe_cli"), "propagate", True)

    @log_calls
    def double(value):
        return value * 2

    with caplog.at_level(logging.DEBUG):
        assert double(value=7) == 14
    assert "double(args=(), kwargs={'value': 7}) -> 14" in caplog.messages


def test_count_calls_keeps_independent_counters():
    first = count_calls(int)
    second = count_calls(int)
    assert first("7") == 7
    assert first("8") == 8
    assert second("9") == 9
    assert (first.call_count, second.call_count) == (2, 1)


def test_retry_succeeds_after_two_failures():
    attempts = []

    @retry(times=3)
    def prepare():
        attempts.append(None)
        if len(attempts) < 3:
            raise RuntimeError("ещё не готово")
        return "готово"

    assert prepare() == "готово"
    assert len(attempts) == 3


def test_retry_reraises_the_last_exception():
    errors = iter([ValueError("первая"), ValueError("вторая"), ValueError("третья")])

    @retry(times=3)
    def prepare():
        raise next(errors)

    with pytest.raises(ValueError, match="^третья$"):
        prepare()


@pytest.mark.parametrize("decorate", [log_calls, count_calls, retry(times=2)])
def test_wraps_preserves_name_and_docstring(decorate):
    @decorate
    def prepare():
        """Готовит ингредиент."""

    assert prepare.__name__ == "prepare"
    assert prepare.__doc__ == "Готовит ингредиент."
