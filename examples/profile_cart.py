"""Профилирует три режима CLI на одинаковых входных данных."""

import cProfile
import json
import os
import pstats
import timeit
from contextlib import redirect_stderr
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from unittest.mock import patch

from shoppingcartcli.cli import MODES, main
from shoppingcartcli.factories import create_category_filter

ITEM_COUNT = 10_000
RUNS = 10
REPEATS = 5


def run() -> None:
    sample_path = Path(__file__).resolve().parents[1] / "data" / "input.json"
    sample = json.loads(sample_path.read_text(encoding="utf-8"))
    items = [sample[index % len(sample)] for index in range(ITEM_COUNT)]
    with TemporaryDirectory() as directory:
        root = Path(directory)
        input_path = root / "input.json"
        input_path.write_text(json.dumps(items, ensure_ascii=False), encoding="utf-8")
        base_args = [
            "-i", str(input_path), "-o", str(root / "output.json"),
            "--category", "Продукты", "--percent", "10", "--rate", "0.2",
        ]

        def run_mode(mode: str) -> None:
            code = main([*base_args, "--mode", mode])
            if code:
                raise RuntimeError(f"Режим {mode} завершился с кодом {code}")

        timings = {}
        with (
            patch("shoppingcartcli.cli.LOG_PATH", root / "app.log"),
            open(os.devnull, "w", encoding="utf-8") as sink,
            redirect_stderr(sink),
        ):
            for mode in MODES:
                run_mode(mode)
                timings[mode] = timeit.repeat(
                    lambda: run_mode(mode), number=RUNS, repeat=REPEATS,
                )
            profile = cProfile.Profile()
            profile.runcall(run_mode, "process")

    pstats.Stats(profile).strip_dirs().sort_stats("cumulative").print_stats(20)
    print(f"\ntimeit | {ITEM_COUNT} товаров | {REPEATS} серий по {RUNS} запусков")
    for mode, seconds in timings.items():
        ms = [duration * 1000 / RUNS for duration in seconds]
        series = ", ".join(f"{value:.2f}" for value in ms)
        print(f"{mode:7s} | {series} мс/запуск | медиана {median(ms):.2f}")

    filter_items = create_category_filter("Продукты")
    seconds = timeit.repeat(lambda: filter_items(items), number=1000, repeat=REPEATS)
    print(f"Фильтр категории | 1000 вызовов | медиана {median(seconds):.4f} с")


if __name__ == "__main__":
    run()
