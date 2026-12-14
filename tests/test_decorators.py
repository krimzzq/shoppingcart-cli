"""Проверяет декораторы вызовов из исходной работы."""

import unittest

import pytest

from shoppingcartcli.decorators import count_calls, log_calls, retry


def test_counters_are_independent():
    first, second = count_calls(int), count_calls(int)
    first("1")
    first("2")
    second("3")
    assert (first.call_count, second.call_count) == (2, 1)


@pytest.mark.parametrize("decorate", [log_calls, count_calls, retry(times=2)])
def test_decorators_preserve_wrapped_metadata(decorate):
    @decorate
    def confirm():
        """Подтверждает заказ."""

    assert confirm.__name__ == "confirm"
    assert confirm.__doc__ == "Подтверждает заказ."


class DecoratorTests(unittest.TestCase):
    """Проверяет лог, счётчик и повторные попытки."""

    def test_log_calls_preserves_name_and_logs_result(self) -> None:
        @log_calls
        def double(price: int) -> int:
            return price * 2

        with self.assertLogs("shoppingcartcli.decorators.tools", "DEBUG") as logs:
            self.assertEqual(double(5), 10)
        self.assertEqual(double.__name__, "double")
        self.assertIn("double: args=(5,)", logs.output[0])
        self.assertIn("Результат: 10", logs.output[1])

    def test_counter_includes_failed_calls(self) -> None:
        @count_calls
        def price(value: str) -> int:
            return int(value)

        self.assertEqual(price("90"), 90)
        with self.assertRaises(ValueError):
            price("чай")
        self.assertEqual(price.call_count, 2)

    def test_log_calls_records_and_reraises_exception(self) -> None:
        @log_calls
        def fail() -> None:
            raise ValueError("Цена недоступна")

        with self.assertLogs("shoppingcartcli.decorators.tools", "DEBUG") as logs:
            with pytest.raises(ValueError, match="Цена недоступна"):
                fail()
        self.assertIn("Ошибка fail: Цена недоступна", logs.output[-1])

    def test_retry_succeeds_or_reraises_last_error(self) -> None:
        attempt = 0

        @retry(times=3)
        def confirm(stop_at: int) -> int:
            nonlocal attempt
            attempt += 1
            if attempt < stop_at:
                raise ConnectionError(str(attempt))
            return attempt

        self.assertEqual(confirm(2), 2)
        with self.assertRaisesRegex(ConnectionError, "^5$"):
            confirm(10)
