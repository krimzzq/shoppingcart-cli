#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

python main.py --help
python main.py -i data/input.json
python main.py -i data/input.json -o data/output.json --category Продукты --percent 10 --rate 0.2 -v
python main.py -i data/input.json -m analyze --category Продукты --percent 10
python main.py -i data/input.json -m stats --category Продукты
python main.py -i data/input.json --format csv
shopping-cart-cli -i data/input.json --config examples/config.json --percent 10 -v

for invalid_input in data/missing.json data; do
    status=0
    python main.py -i "$invalid_input" || status=$?
    printf 'Код выхода для %s: %s\n' "$invalid_input" "$status"
    test "$status" -eq 1
done
