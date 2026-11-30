"""Запускает консольную утилиту из корня репозитория."""

import sys
from pathlib import Path

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
    from shoppingcartcli.cli import main

    sys.exit(main())
