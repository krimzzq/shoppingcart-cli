"""Проверки контрактов CLI для JSON, файлов и конфига."""

import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from shoppingcartcli.cli import main

ITEM = {"name": "Чай", "category": "Продукты", "price": 250}


class CartCLITests(unittest.TestCase):
    """Проверяет CLI с реальными временными файлами."""

    def setUp(self) -> None:
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.source = self.root / "input.json"
        self.source.write_text(json.dumps([ITEM]), encoding="utf-8")
        self.log = self.root / "data" / "app.log"
        log_patch = patch("shoppingcartcli.cli.LOG_PATH", self.log)
        log_patch.start()
        self.addCleanup(log_patch.stop)

    def run_cli(self, *options: str) -> tuple[int, str, str]:
        """Запускает CLI и сохраняет оба потока вывода."""
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            code = main(["-i", str(self.source), *options])
        return code, output.getvalue(), errors.getvalue()

    def test_process_writes_sorted_steps_and_appends_log(self) -> None:
        output = self.root / "nested" / "output.json"
        options = [
            "--rate", "0.2", "--percent", "10", "--category", "Продукты",
            "-o", str(output),
        ]
        code, _, stderr = self.run_cli(*options)
        self.assertEqual(code, 0)
        self.assertIn("[INFO] К оплате: 270.00 руб.", stderr)
        self.assertNotIn("[DEBUG]", stderr)
        result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result, [{**ITEM, "price": 270.0}])
        first_log = self.log.read_text(encoding="utf-8")
        self.assertIn("[DEBUG] Шаг 1, filter_category", first_log)
        self.assertIn("[DEBUG] Шаг 2, apply_discount", first_log)
        self.assertIn("[DEBUG] Шаг 3, add_tax", first_log)
        code, _, stderr = self.run_cli(*options, "--verbose")
        self.assertEqual(code, 0)
        self.assertEqual(stderr.count("[DEBUG] Шаг 1, filter_category"), 1)
        combined_log = self.log.read_text(encoding="utf-8")
        self.assertTrue(combined_log.startswith(first_log))
        self.assertEqual(combined_log.count("[DEBUG] Шаг 1, filter_category"), 2)

    def test_bad_json_and_wrong_price_return_three(self) -> None:
        for bad in ('[{"name":', json.dumps([{**ITEM, "price": True}])):
            with self.subTest(data=bad):
                self.source.write_text(bad, encoding="utf-8")
                self.assertEqual(self.run_cli()[0], 3)
        self.assertIn("[ERROR]", self.log.read_text(encoding="utf-8"))

    def test_empty_file_and_output_protection(self) -> None:
        self.source.write_text("", encoding="utf-8")
        output = self.root / "output.json"
        code, _, stderr = self.run_cli("-o", str(output))
        self.assertEqual(code, 0)
        self.assertIn("Файл пуст", stderr)
        self.assertEqual(json.loads(output.read_text(encoding="utf-8")), [])
        self.assertEqual(self.run_cli("-o", str(self.source))[0], 2)

    def test_config_override_for_csv(self) -> None:
        config = self.root / "config.json"
        config.write_text(json.dumps({"percent": 5, "format": "csv"}),
                          encoding="utf-8")
        output = self.root / "output.csv"
        code, _, _ = self.run_cli("--config", str(config), "--percent",
                                  "10", "-o", str(output))
        self.assertEqual(code, 0)
        self.assertEqual(output.read_text(encoding="utf-8").splitlines(),
                         ["name,category,price", "Чай,Продукты,225.0"])
