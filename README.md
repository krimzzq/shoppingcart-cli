# shoppingcart-cli

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![MIT](https://img.shields.io/badge/License-MIT-green)
[![Tests](https://github.com/krimzzq/shoppingcart-cli/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/krimzzq/shoppingcart-cli/actions/workflows/tests.yml)

Консольная утилита для обработки корзины товаров по заданной категории, скидке и ставке налога. Сохраняет результат, показывает историю операций и выводит статистику корзины.

[Репозиторий на GitHub](https://github.com/krimzzq/shoppingcart-cli) · [Отчёт ЛР № 10](REPORT.md) · [Версия ЛР № 11](https://github.com/krimzzq/shoppingcart-cli/tree/05685b45d5237e24b9490c8125603e0b741e6a18) · [Покрытие ЛР № 12](REPORT_COVERAGE.md)

## ЛР № 12. Кулинарный конвейер, вариант 9

Варианту 9 соответствует `Closure_3`. Кулинарные фабрики, декораторы, класс `Recipe` и конвейер из исправленного примера ЛР № 11 находятся в `src/recipe_cli/`. Рядом доступна утилита корзины из ЛР № 10–11.

```shell
python -m pip install -e .
python -m recipe_cli -i data/ingredients.json --thickness 2 --sauce соевый --temperature 180
python -m recipe_cli -i data/ingredients.json -m analyze --temperature 180
python -m recipe_cli -i data/ingredients.json -m stats --thickness 2 -v
```

Вход — JSON-массив строк в UTF-8. Операции выполняются в порядке «нарезка, маринование, нагрев». `process` выводит обработанные ингредиенты в JSON, `analyze` показывает рецепт и историю операций, `stats` выдаёт количество ингредиентов и шагов. Журнал пишется в `data/recipe.log`. Флаг `-v` показывает `DEBUG` в консоли. Коды завершения — `0` при успехе, `1` при ошибке чтения, `2` при неверных аргументах или ошибке открытия журнала и `3` при неверном JSON или его структуре.

## Вариант и предметная область

Логирование и профилирование в ЛР № 11 выполнены на проекте корзины покупок (`Closure_6`) из ЛР № 10. Для индивидуального задания по отладке вариант 9 соответствует кулинарному конвейеру `Closure_3`. Исправленный скрипт находится в `examples/closure_3.py`.

Сохранены три фабрики преобразований и `create_pipeline`, декораторы `log_calls`, `count_calls`, `retry`, класс `ShoppingCart` и класс `CheckoutPipeline`. Режимы CLI используют фабрики и классы из пакета.

## Выбор формата

Входной JSON подходит для списка словарей, потому что каждый товар хранит несколько полей разных типов: название, категорию и цену.

## Структура проекта корзины (ЛР № 10–11)

```text
shoppingcart-cli/
├── .github/workflows/tests.yml
├── .gitattributes
├── .gitignore
├── LICENSE
├── README.md
├── REPORT.md
├── REPORT_DEBUGGING.md
├── REPORT_PROFILING.md
├── main.py
├── pyproject.toml
├── requirements.txt
├── data/
│   └── input.json
├── examples/
│   ├── closure_3.py
│   ├── config.json
│   ├── demo_usage.sh
│   └── profile_cart.py
├── src/shoppingcartcli/
│   ├── __init__.py
│   ├── cli.py
│   ├── fileio.py
│   ├── logger.py
│   ├── analyzers/       # ShoppingCart, история, итог и статистика
│   ├── decorators/      # журнал вызовов, счётчик и повторы
│   ├── factories/       # категория, скидка, налог, композиция
│   └── pipeline/        # CheckoutPipeline и промежуточные результаты
└── tests/
    ├── __init__.py
    ├── test_analyzers.py
    ├── test_cli.py
    ├── test_closure_3.py
    ├── test_decorators.py
    ├── test_factories.py
    └── test_pipeline.py
```

## Установка

Нужен Python 3.10 или новее. Скачайте ZIP с GitHub и распакуйте его или клонируйте репозиторий через Git.

```shell
git clone https://github.com/krimzzq/shoppingcart-cli.git
cd shoppingcart-cli
```

Из папки проекта можно сразу выполнить `python main.py --help` и остальные команды с `main.py`. Для команды `shopping-cart-cli` и запуска тестов установите пакет через `python -m pip install -e .`. Сторонних зависимостей для работы утилиты нет.

## Примеры запуска

```shell
python main.py --help
python main.py -i data/input.json
python main.py -i data/input.json -o data/output.json --category Продукты --percent 10 --rate 0.2 -v
python main.py -i data/input.json -m analyze --category Продукты --percent 10
python main.py -i data/input.json -m stats --category Продукты
python main.py -i data/input.json --format csv
shopping-cart-cli -i data/input.json --config examples/config.json --percent 10 -v
```

- `process` фильтрует товары, применяет скидку, начисляет налог и записывает результат. Порядок операций фиксирован. Без параметров утилита предупреждает, что использует исходную корзину. В примере с фильтром итог составляет **864,00 руб.** за три товара.
- `analyze` показывает первые три позиции, размер корзины и имена выполненных операций.
- `stats` показывает количество товаров и категорий, общую стоимость, минимальную и максимальную цены. Для пустой корзины все показатели равны нулю. Выбранные операции учитываются во всех режимах.

### Два сценария ошибок для защиты

```powershell
python main.py -i data/missing.json
$LASTEXITCODE
python main.py -i data
$LASTEXITCODE
```

Ожидаемый код в обоих случаях — `1`. В Bash код доступен через `$?` после каждой команды. Запуск всей демонстрации в Bash: `bash examples/demo_usage.sh`.

## Входной файл

```json
[
  {"name": "Чай", "category": "Продукты", "price": 250.0},
  {"name": "Тетрадь", "category": "Канцтовары", "price": 90.0}
]
```

Корневой элемент — массив. Для каждой позиции `name` и `category` должны быть строками, `price` — конечным числом в рублях. В JSON-результате сохраняются дополнительные поля товаров. CSV содержит столбцы `name`, `category` и `price`. В режиме `process` цены сохраняются с точностью исходных вычислений, итоговая сумма округляется до двух знаков по правилам ЛР № 8.

## Аргументы CLI

| Аргумент | Тип или значение по умолчанию | Назначение |
| --- | --- | --- |
| `-i`, `--input` | Путь, обязательный | Входной JSON в UTF-8 |
| `-o`, `--output` | Путь, `data/output.json` или `data/output.csv` | Файл результата для `process` |
| `-m`, `--mode` | `process`, `analyze`, `stats`. По умолчанию `process` | Режим работы |
| `-v`, `--verbose` | Флаг, выключен | Сообщения уровня DEBUG в консоли |
| `--category` | Строка, необязательный | Фильтр по точному совпадению категории |
| `--percent` | Дробное число, необязательный | Скидка в процентах. Пример `10` для 10 % |
| `--rate` | Дробное число, необязательный | Налог в долях единицы. Пример `0.2` для 20 % |
| `--format` | `json` или `csv`. По умолчанию `json` | Формат результата для `process` |
| `--config` | Путь, необязательный | Конфиг JSON с параметрами по умолчанию |
| `-h`, `--help` | Флаг | Показ справки |

JSON-конфиг принимает ключи `mode`, `format`, `category`, `percent`, `rate`. Явно указанный аргумент CLI перекрывает соответствующее значение из конфига.

Коды выхода

| Код | Значение |
| --- | --- |
| `0` | Успех, включая обработку пустого файла с предупреждением |
| `1` | Ошибка чтения, отсутствующий вход или папка вместо файла |
| `2` | Ошибка записи или неправильное использование CLI |
| `3` | Некорректный JSON, структура данных или конфиг |

## Логирование

Консольный обработчик пишет в `stderr`. По умолчанию видны `INFO` (загрузка, режим, итог), `WARNING` (например, пустой вход) и `ERROR` (например, ошибка чтения или записи). Флаг `-v` добавляет `DEBUG` с параметрами запуска и шагами обработки. Декоратор `log_calls` также использует `DEBUG`.

Все уровни дозаписываются в `data/app.log` в UTF-8. Формат строки — `[YYYY-MM-DD HH:MM:SS] [LEVEL] сообщение`. При достижении 1 МиБ обработчик ротирует журнал и хранит до трёх предыдущих файлов.

```powershell
python main.py -i data/input.json -m process --percent 10
python main.py -i data/input.json -m process --percent 10 -v
Get-Content data/app.log -Tail 30 -Encoding UTF8
```

## Отладка

Для показа ошибки маринования запустите приложенный к заданию исходник в Python Debugger в VS Code. Поставьте точку останова на строке 49 (`if i == 0`), запустите отладку и дождитесь теста 2. С помощью Step Over пройдите две итерации и посмотрите `i`, `ing` и `result` в Variables. При `i == 1` лук добавляется без соуса. Эту же проверку можно выполнить в `pdb` по [отчёту об отладке](REPORT_DEBUGGING.md).

Запуск исправленной версии и её регрессионных тестов

```shell
python examples/closure_3.py
python -m unittest tests.test_closure_3 -v
```

## Профилирование

```shell
python -m cProfile -s cumulative main.py -i data/input.json -m process --percent 10
python -m cProfile -o data/process.prof main.py -i data/input.json -m process --percent 10
python -m pstats data/process.prof
python -m pip install -e .
python -m examples.profile_cart
```

Воспроизводимый сценарий `examples/profile_cart.py` сравнивает `process`, `analyze` и `stats` через `timeit`, а также выводит 20 строк отчёта `cProfile` по режиму `process`. Размер входа, замеры и выводы приведены в [отчёте о профилировании](REPORT_PROFILING.md).

## Тестирование

```shell
python -m pip install -r requirements.txt
python -m pytest tests/ -v
python -m pytest tests/recipe/ -v
```

Набор `tests/recipe/` проверяет фабрики на обычных и граничных данных, независимость замыканий, декораторы и `functools.wraps`, историю рецепта и порядок шагов конвейера. Тесты используют фикстуры, параметризацию, `pytest.raises` и проверки кодов выхода `0–3`. Общий прогон включает проверки корзины из предыдущих работ.

## Покрытие кода

```shell
python -m coverage run -m pytest tests/ -v
python -m coverage report
python -m coverage html
```

Прошли 84 теста. Покрытие строк `recipe_cli` составило **100%**, общее покрытие `src/` — **95,9%**. Полный вывод и анализ пропущенных строк приведены в [отчёте ЛР № 12](REPORT_COVERAGE.md).

## Автор и группа

Автор — [krimzzq](https://github.com/krimzzq). Учебная группа — ИТ-8.
