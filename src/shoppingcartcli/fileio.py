"""Чтение входных товаров, запись результатов и журнал работы."""

import csv
import json
import math
import stat
from contextlib import suppress
from datetime import datetime
from pathlib import Path
from tempfile import NamedTemporaryFile
from typing import TextIO, cast

from .factories import Item

FIELDS = ("name", "category", "price")


class FileError(Exception):
    """Ошибка файловой операции с кодом завершения CLI."""

    def __init__(self, code: int, message: str) -> None:
        """Сохраняет код завершения и сообщение."""
        super().__init__(message)
        self.code = code


def _read_text(path: Path) -> str:
    try:
        if not stat.S_ISREG(path.stat().st_mode):
            message = f"Путь указывает на папку или иной объект: {path}"
            raise FileError(1, message)
        return path.read_text(encoding="utf-8").removeprefix("\ufeff")
    except UnicodeDecodeError as error:
        raise FileError(3, f"Файл {path} должен быть в UTF-8.") from error
    except FileNotFoundError as error:
        raise FileError(1, f"Файл не найден: {path}") from error
    except OSError as error:
        message = f"Не удалось прочитать файл {path}: {error}"
        raise FileError(1, message) from error


def _number(token: str) -> float:
    value = float(token)
    if not math.isfinite(value):
        raise ValueError("число должно быть конечным")
    return value


def _parse_json(text: str, path: Path) -> object:
    try:
        return json.loads(text, parse_float=_number, parse_constant=_number)
    except json.JSONDecodeError as error:
        message = (
            f"Некорректный JSON: {path}, строка {error.lineno}, "
            f"столбец {error.colno}."
        )
        raise FileError(3, message) from error
    except (ValueError, RecursionError) as error:
        raise FileError(3, f"Некорректные данные JSON: {path}.") from error


def _valid_price(value: object) -> bool:
    if type(value) not in (int, float):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def load_data(path: Path) -> tuple[list[Item], int, bool]:
    """Читает JSON-массив товаров, число символов и признак пустого файла."""
    text = _read_text(path)
    if not text.strip():
        return [], len(text), True
    records = _parse_json(text, path)
    if not isinstance(records, list):
        raise FileError(3, f"В файле {path} ожидается JSON-массив товаров.")
    for index, row in enumerate(records, 1):
        if not (
            isinstance(row, dict)
            and isinstance(row.get("name"), str)
            and isinstance(row.get("category"), str)
            and _valid_price(row.get("price"))
        ):
            message = (
                f"Некорректный товар № {index} в {path}: ожидаются строки "
                "name и category и конечное число price."
            )
            raise FileError(3, message)
    return cast(list[Item], records), len(text), False


def load_settings(path: Path) -> dict[str, object]:
    """Читает JSON-объект с настройками."""
    data = _parse_json(_read_text(path), path)
    if not isinstance(data, dict):
        raise FileError(3, f"В конфиге {path} ожидается JSON-объект.")
    return data


def same_path(first: Path, second: Path) -> bool:
    """Проверяет, указывают ли пути на один файл, включая ссылки."""
    if first.resolve() == second.resolve():
        return True
    try:
        return first.samefile(second)
    except FileNotFoundError:
        return False


def save_data(path: Path, items: list[Item], output_format: str) -> None:
    """Создаёт каталог и атомарно записывает JSON или CSV в UTF-8."""
    temporary = None
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(
            mode="w", encoding="utf-8", newline="", dir=path.parent,
            prefix=".cart-", suffix=".tmp", delete=False,
        ) as stream:
            temporary = Path(stream.name)
            if output_format == "csv":
                writer = csv.DictWriter(stream, fieldnames=FIELDS,
                                        extrasaction="ignore")
                writer.writeheader()
                writer.writerows(items)
            else:
                json.dump(items, stream, ensure_ascii=False, indent=2,
                          allow_nan=False)
                stream.write("\n")
        temporary.replace(path)
    except OSError as error:
        message = f"Не удалось записать файл {path}: {error.strerror or error}"
        raise FileError(2, message) from error
    except UnicodeError as error:
        message = f"Не удалось записать файл {path} в UTF-8."
        raise FileError(2, message) from error
    finally:
        if temporary is not None:
            with suppress(OSError):
                temporary.unlink(missing_ok=True)


def write_log(stream: TextIO, level: str, message: str) -> None:
    """Дозаписывает одну запись с меткой местного времени."""
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    safe = message.replace("\r", "\\r").replace("\n", "\\n")
    stream.write(f"[{stamp}] [{level}] {safe}\n")
    stream.flush()
