# shoppingcart-cli

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
[![Tests](https://github.com/krimzzq/shoppingcart-cli/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/krimzzq/shoppingcart-cli/actions/workflows/tests.yml)

Консольная утилита корзины покупок по заданию `Closure_6`. Она отбирает товары по категории, применяет скидку и налог, сохраняет результат и показывает историю или статистику корзины.

[Отчёт ЛР № 10](REPORT.md) · [Отладка ЛР № 11](REPORT_DEBUGGING.md) · [Профилирование ЛР № 11](REPORT_PROFILING.md) · [Покрытие ЛР № 12](REPORT_COVERAGE.md)

## Запуск корзины

Из корня репозитория в PowerShell или Bash:

```shell
python main.py --help
python main.py -i data/input.json --category Продукты --percent 10 --rate 0.2 -v
python main.py -i data/input.json -m analyze --percent 10
python main.py -i data/input.json -m stats
```

Операции применяются в порядке «категория, скидка, налог». `process` записывает результат, `analyze` показывает содержимое корзины и историю, `stats` выводит количество товаров и категорий, сумму, минимум и максимум.

| Аргумент | Назначение |
| --- | --- |
| `-i`, `--input` | Обязательный JSON в UTF-8. Корень — список товаров с полями `name`, `category` и числовым `price`. |
| `-o`, `--output` | Путь для режима `process`. По умолчанию `data/output.json` или `data/output.csv`. |
| `-m`, `--mode` | `process` (по умолчанию), `analyze` или `stats`. |
| `--category` | Точное совпадение категории. |
| `--percent` | Скидка в процентах. Значение `10` означает 10%. |
| `--rate` | Налог в долях единицы. Значение `0.2` означает 20%. |
| `--format` | Формат результата `json` или `csv`. |
| `--config` | JSON с настройками. Явные аргументы имеют приоритет. |
| `-v`, `--verbose` | Сообщения `DEBUG` в консоли. |

Коды выхода: `0` — успех, `1` — ошибка чтения, `2` — неверные аргументы или ошибка записи, `3` — неверный JSON, данные или конфиг. Для команды `shopping-cart-cli` установи пакет через `python -m pip install -e .`.

## Логирование

В терминал выводятся `INFO`, `WARNING` и `ERROR`. Флаг `-v` показывает `DEBUG` с параметрами и шагами обработки. В `data/app.log` записываются все уровни, включая `DEBUG`. Журнал дозаписывается в UTF-8 и ротируется около 1 МиБ с хранением трёх предыдущих файлов.

```powershell
python main.py -i data/input.json --percent 10
python main.py -i data/input.json --percent 10 -v
Get-Content data/app.log -Tail 20 -Encoding UTF8
```

Реализация находится в `src/shoppingcartcli/logger.py`, `cli.py`, `pipeline/processor.py` и `decorators/tools.py`.

## Отладка

В [отчёте](REPORT_DEBUGGING.md) разобраны семь ошибок на примерах скидки, фильтра, налога, истории и порядка товаров. Оригинальный скрипт с намеренными ошибками доступен в [examples/баг_для_closure_6.py](examples/баг_для_closure_6.py). Запусти его в `pdb` из корня репозитория и поставь точку останова на строке 34.

```bash
python3 -m pdb "examples/баг_для_closure_6.py"
```

Исправленная демонстрация вызывает те же функции и классы, которыми пользуется CLI.

```shell
python examples/closure_6.py
python -m pip install -e .
python -m unittest tests.test_closure_6 -v
```

## Профилирование

```shell
python -m cProfile -s cumulative main.py -i data/input.json --percent 10
python -m pip install -e .
python -m examples.profile_cart
```

В [отчёте](REPORT_PROFILING.md) приведены замеры `cProfile` и сравнение трёх режимов через `timeit` на 10 000 товаров.

## Тестирование

```shell
python -m pip install -r requirements.txt
python -m pytest tests/ -v
```

Тесты проверяют скидку, налог и фильтрацию, декораторы, корзину и конвейер. В `tests/conftest.py` находится фикстура с товарами, в `tests/test_factories.py` — параметризованные тесты, в `tests/test_edge_cases.py` — проверки исключений.

## Покрытие кода

```shell
python -m coverage run -m pytest tests/ -v
python -m coverage report
```

Локально прошли 60 тестовых случаев. Покрытие строк корзины составило **96,1%**. Область замера настроена в `pyproject.toml`, результаты по файлам есть в [отчёте](REPORT_COVERAGE.md).

## Автор и группа

[krimzzq](https://github.com/krimzzq), группа ИТ-8.
