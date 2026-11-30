"""Проверяет декораторы вызовов из исходной работы."""

import unittest
from contextlib import redirect_stdout
from io import StringIO

from shoppingcartcli.decorators import count_calls, log_calls, retry


class DecoratorTests(unittest.TestCase):
    """Проверяет лог, счётчик и повторные попытки."""

    def test_log_calls_preserves_name_and_prints_result(self) -> None:
        @log_calls
        def double(price: int) -> int:
            return price * 2

        output = StringIO()
        with redirect_stdout(output):
            self.assertEqual(double(5), 10)
        self.assertEqual(double.__name__, "double")
        self.assertIn("double: args=(5,)", output.getvalue())
        self.assertIn("Результат: 10", output.getvalue())

    def test_counter_includes_failed_calls(self) -> None:
        @count_calls
        def price(value: str) -> int:
            return int(value)

        self.assertEqual(price("90"), 90)
        with self.assertRaises(ValueError):
            price("чай")
        self.assertEqual(price.call_count, 2)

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
