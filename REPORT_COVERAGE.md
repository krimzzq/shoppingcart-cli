# Отчёт о покрытии. ЛР № 12

Предметная область `Closure_6` — корзина покупок. Область покрытия включает пакет `src/shoppingcartcli`. Замер выполнен на Windows с Python 3.12.16, pytest 9.2.0 и coverage 7.18.0.

## Запуск

```shell
python -m pip install -r requirements.txt
python -m coverage run -m pytest tests/ -v
python -m coverage report

python3 -m cProfile -s cumulative main.py -i data/input.json > profile.out
head -n 15 profile.out
```

Прошли **60 тестовых случаев** и два `unittest`-подтеста. Покрытие строк составляет **96,1%** (365 из 380). Порог задания — 70%.

## Что проверено

| Где | Проверки |
| --- | --- |
| `tests/test_factories.py`, `tests/conftest.py` | По три набора входов для скидки, фильтра и налога. Фикстура с товарами, граничные значения, независимость замыканий и порядок композиции. |
| `tests/test_decorators.py` | Логирование успешного и ошибочного вызова, отдельные счётчики, повторная попытка, проброс последней ошибки и сохранение метаданных через `functools.wraps`. |
| `tests/test_analyzers.py`, `tests/test_pipeline.py`, `tests/test_closure_6.py` | Представление и история корзины, статистика, порядок операций и семь регрессий из ЛР № 11. |
| `tests/test_edge_cases.py` | Пустой и одноэлементный вход, неверные аргументы, ноль попыток и сохранность старых данных при сбое замены файла. |
| `tests/test_cli.py`, `tests/test_cart_integration.py` | Коды выхода 0–3, режимы, запись JSON и CSV, уровень `DEBUG`, дозапись журнала, отсутствующий вход и ошибки конфига. |

## Вывод coverage report

```text
Name                                            Stmts   Miss  Cover   Missing
-----------------------------------------------------------------------------
src/shoppingcartcli/__init__.py                     4      0 100.0%
src/shoppingcartcli/analyzers/__init__.py           2      0 100.0%
src/shoppingcartcli/analyzers/analyzer.py          22      0 100.0%
src/shoppingcartcli/cli.py                        134      8  94.0%   85-86, 111-113, 202-204
src/shoppingcartcli/decorators/__init__.py          2      0 100.0%
src/shoppingcartcli/decorators/tools.py            45      0 100.0%
src/shoppingcartcli/factories/__init__.py           2      0 100.0%
src/shoppingcartcli/factories/transformers.py      26      0 100.0%
src/shoppingcartcli/fileio.py                      93      7  92.5%   37-38, 66-67, 134-136
src/shoppingcartcli/logger.py                      28      0 100.0%
src/shoppingcartcli/pipeline/__init__.py            2      0 100.0%
src/shoppingcartcli/pipeline/processor.py          20      0 100.0%
-----------------------------------------------------------------------------
TOTAL                                             380     15  96.1%
```

## Какие строки остались

- `fileio.py` (92,5%) — отдельные ошибки чтения и кодирования, а также переполнение при проверке очень большого целого числа.
- `cli.py` (94,0%) — отдельные исключения при обработке конфига, сбой проверки пути и ошибка открытия журнала.

GitHub Actions запускает программу и тесты на Linux и Windows и проверяет минимальное покрытие 70%. Для HTML-отчёта выполни `python -m coverage html` и открой `htmlcov/index.html`.
