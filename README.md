# shoppingcart-cli

![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)
![MIT](https://img.shields.io/badge/License-MIT-green)
[![Tests](https://github.com/krimzzq/shoppingcart-cli/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/krimzzq/shoppingcart-cli/actions/workflows/tests.yml)

Консольная утилита для обработки корзины товаров по заданной категории, скидке и ставке налога. Сохраняет результат, показывает историю операций и выводит статистику корзины.

[Репозиторий на GitHub](https://github.com/krimzzq/shoppingcart-cli) · [Отчёт о проверке](REPORT.md)

## Вариант и предметная область

ЛР № 10 на базе предоставленного `laba8.py`. Предметная область — корзина покупок, задание `Closure_6`. По таблице ЛР № 8 это задание соответствует номерам 6 и 12, а внутри исходного файла индивидуальный номер не указан. Названный ранее вариант 9 соответствует `Closure_3`.

Сохранены три фабрики преобразований и `create_pipeline`, декораторы `log_calls`, `count_calls`, `retry`, класс `ShoppingCart` и класс `CheckoutPipeline`. Режимы CLI используют фабрики и классы из пакета.

## Выбор формата

Входной JSON подходит для списка словарей, потому что каждый товар хранит несколько полей разных типов: название, категорию и цену.

## Структура проекта

```text
shoppingcart-cli/
├── .github/workflows/tests.yml
├── .gitattributes
├── .gitignore
├── LICENSE
├── README.md
├── REPORT.md
├── main.py
├── pyproject.toml
├── requirements.txt
├── data/
│   └── input.json
├── examples/
│   ├── config.json
│   └── demo_usage.sh
├── src/shoppingcartcli/
│   ├── __init__.py
│   ├── cli.py
│   ├── fileio.py
│   ├── analyzers/       # ShoppingCart, история, итог и статистика
│   ├── decorators/      # журнал вызовов, счётчик и повторы
│   ├── factories/       # категория, скидка, налог, композиция
│   └── pipeline/        # CheckoutPipeline и промежуточные результаты
└── tests/
    ├── __init__.py
    ├── test_analyzers.py
    ├── test_cli.py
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
| `-v`, `--verbose` | Флаг, выключен | Промежуточные результаты |
| `--category` | Строка, необязательный | Фильтр по точному совпадению категории |
| `--percent` | Дробное число, необязательный | Скидка в процентах. Пример `10` для 10 % |
| `--rate` | Дробное число, необязательный | Налог в долях единицы. Пример `0.2` для 20 % |
| `--format` | `json` или `csv`. По умолчанию `json` | Формат результата для `process` |
| `--config` | Путь, необязательный | Конфиг JSON с параметрами по умолчанию |
| `-h`, `--help` | Флаг | Показ справки |

JSON-конфиг принимает ключи `mode`, `format`, `category`, `percent`, `rate`. Явно указанный аргумент CLI перекрывает соответствующее значение из конфига.

Журнал дозаписывается в `data/app.log`. Коды выхода:

| Код | Значение |
| --- | --- |
| `0` | Успех, включая обработку пустого файла с предупреждением |
| `1` | Ошибка чтения, отсутствующий вход или папка вместо файла |
| `2` | Ошибка записи или неправильное использование CLI |
| `3` | Некорректный JSON, структура данных или конфиг |

## Тесты

```shell
python -c "from shoppingcartcli.factories import create_category_filter"
python -m unittest discover tests -v
```

В тестах проверяются фабрики, декораторы, корзина и конвейер, а также файловые ошибки, приоритет параметров CLI и дозапись журнала. GitHub Actions запускает тесты на Linux и Windows при каждом push.

## Автор и группа

Автор — [krimzzq](https://github.com/krimzzq). Учебная группа — ИТ-8.
