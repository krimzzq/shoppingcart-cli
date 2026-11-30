# Отчёт по лабораторной работе № 10

Задание `Closure_6` из предоставленной ЛР № 8. Предметная область — корзина товаров. JSON подходит для списка записей с названием, категорией и числовой ценой. [Таблица аргументов CLI](README.md#аргументы-cli).

## Сопоставление с исходной ЛР № 8

На четырёх исходных товарах сравнил результаты перенесённых фабрик, промежуточный вывод и итог конвейера, представление корзины и историю. Отдельно сравнил декораторы на повторном вызове с временной ошибкой.

```text
Фабрики, результат и вывод конвейера, история корзины и декораторы совпали.
```

## История Git

Вывод `git log --graph --oneline --all` на момент проверки перед добавлением отчёта.

```text
* 5ec88c9 docs: Описал запуск программы и показ на защите
*   fb95a1c chore: Объединил команды и обработку файлов в основной ветке
|\
| * c98171b ci: Настроил проверку программы на Linux и Windows
| * 77d587e test: Проверил ошибки файлов, настройки и дозапись журнала
| * 8996030 feat: Реализовал запуск из терминала и три режима корзины
| * 413a212 feat: Добавил чтение JSON, запись результатов и журнал
|/
*   5ece761 chore: Объединил модули ЛР № 8 в основной ветке
|\
| * c3c7cd5 test: Добавил тесты корзины, фабрик, декораторов и конвейера
| * 5dce61c refactor: Перенёс код ЛР № 8 в четыре модуля
|/
* a919087 chore: Добавил лицензию, список зависимостей и правила Git
```

## Тесты

`python -m unittest discover tests -v`

```text
test_history_and_representation (test_analyzers.ShoppingCartTests.test_history_and_representation) ... ok
test_only_first_three_items_are_shown (test_analyzers.ShoppingCartTests.test_only_first_three_items_are_shown) ... ok
test_order_total_and_statistics (test_analyzers.ShoppingCartTests.test_order_total_and_statistics) ... ok
test_bad_json_and_wrong_price_return_three (test_cli.CartCLITests.test_bad_json_and_wrong_price_return_three) ... ok
test_config_override_for_csv (test_cli.CartCLITests.test_config_override_for_csv) ... ok
test_empty_file_and_output_protection (test_cli.CartCLITests.test_empty_file_and_output_protection) ... ok
test_process_writes_sorted_steps_and_appends_log (test_cli.CartCLITests.test_process_writes_sorted_steps_and_appends_log) ... ok
test_counter_includes_failed_calls (test_decorators.DecoratorTests.test_counter_includes_failed_calls) ... ok
test_log_calls_preserves_name_and_prints_result (test_decorators.DecoratorTests.test_log_calls_preserves_name_and_prints_result) ... ok
test_retry_succeeds_or_reraises_last_error (test_decorators.DecoratorTests.test_retry_succeeds_or_reraises_last_error) ... ok
test_category_exact_match_and_copy (test_factories.FactoryTests.test_category_exact_match_and_copy) ... ok
test_discount_closures_capture_separate_rates (test_factories.FactoryTests.test_discount_closures_capture_separate_rates) ... ok
test_pipeline_and_tax (test_factories.FactoryTests.test_pipeline_and_tax) ... ok
test_empty_pipeline_leaves_input_as_is (test_pipeline.CheckoutPipelineTests.test_empty_pipeline_leaves_input_as_is) ... ok
test_step_callback (test_pipeline.CheckoutPipelineTests.test_step_callback) ... ok
test_steps_and_final_result (test_pipeline.CheckoutPipelineTests.test_steps_and_final_result) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.115s

OK
```

## Файлы и ошибки

Проверено в Windows на Python 3.14.7. В сценарии чтения другой процесс держал файл открытым без общего доступа. Для проверки записи на целевой файл был установлен атрибут «только чтение». `cart-check-TMP` обозначает временную папку проверки.

### Создание вложенного каталога

`python main.py -i data/input.json -o cart-check-TMP\new\nested\result.json --category Продукты --percent 10 --rate 0.2`

```text
Сохранено в cart-check-TMP\new\nested\result.json (3 товаров).
К оплате: 864.00 руб.
Код выхода: 0
```

### Файл отсутствует

`python main.py -i cart-check-TMP\missing.json`

```text
Ошибка: Файл не найден: cart-check-TMP\missing.json
Код выхода: 1
```

### Папка вместо файла

`python main.py -i data`

```text
Ошибка: Путь указывает на папку или иной объект: data
Код выхода: 1
```

### Пустой вход

`python main.py -i cart-check-TMP\empty.json`

```text
Сохранено в data\output.json (0 товаров).
К оплате: 0.00 руб.
Предупреждение: Файл пуст. Продолжаю с пустой корзиной.
Предупреждение: Операции не заданы. Использую исходную корзину.
Код выхода: 0
```

### Битый JSON

`python main.py -i cart-check-TMP\broken.json`

```text
Ошибка: Некорректный JSON: cart-check-TMP\broken.json, строка 1, столбец 10.
Код выхода: 3
```

### Неправильная структура

`python main.py -i cart-check-TMP\not_a_cart.json`

```text
Ошибка: Некорректный товар № 1 в cart-check-TMP\not_a_cart.json: ожидаются строки name и category и конечное число price.
Код выхода: 3
```

### Чтение закрыто

`python main.py -i cart-check-TMP\locked.json`

```text
Ошибка: Не удалось прочитать файл cart-check-TMP\locked.json: [Errno 13] Permission denied: 'cart-check-TMP\\locked.json'
Код выхода: 1
```

### Запись закрыта

`python main.py -i data/input.json -o cart-check-TMP\readonly.json`

```text
Предупреждение: Операции не заданы. Использую исходную корзину.
Ошибка: Не удалось записать файл cart-check-TMP\readonly.json: Отказано в доступе
Код выхода: 2
```

## Пример журнала

```text
[2026-11-30 19:59:46] [INFO] Запуск shopping-cart-cli 1.0.0
[2026-11-30 19:59:46] [INFO] Аргументы: {'input': WindowsPath('data/input.json'), 'output': WindowsPath('data/output.json'), 'mode': None, 'verbose': True, 'category': 'Продукты', 'percent': 10.0, 'rate': 0.2, 'format': None, 'config': None}
[2026-11-30 19:59:46] [INFO] Загружен файл: data\input.json (249 символов, 4 товаров)
[2026-11-30 19:59:46] [INFO] Выбрано операций: 3. Режим: process
[2026-11-30 19:59:46] [INFO] Шаг 1, filter_category: 3 товаров
[2026-11-30 19:59:46] [INFO] Шаг 2, apply_discount: 3 товаров
[2026-11-30 19:59:46] [INFO] Шаг 3, add_tax: 3 товаров
[2026-11-30 19:59:46] [INFO] Сохранён файл: data\output.json (3 товаров)
[2026-11-30 19:59:46] [INFO] Завершение с кодом 0
```
