import json
import runpy
import sys

import pytest

from recipe_cli.cli import main


@pytest.fixture
def app(tmp_path, monkeypatch, ingredients):
    source = tmp_path / "input.json"
    source.write_text(json.dumps(ingredients, ensure_ascii=False), encoding="utf-8")
    log = tmp_path / "logs" / "recipe.log"
    monkeypatch.setattr("recipe_cli.cli.LOG_PATH", log)
    return source, log


def test_process_runs_all_operations_and_outputs_json(app, capsys):
    source, _ = app
    assert main(["-i", str(source), "--temperature", "180", "--thickness", "2",
                 "--sauce", "соевый"]) == 0
    assert json.loads(capsys.readouterr().out)[0] == "морковь_sliced_2.0mm_in_соевый_heated_180C"


def test_analyze_mode_reports_history(app, capsys):
    source, _ = app
    assert main(["-i", str(source), "-m", "analyze", "--temperature", "180"]) == 0
    assert "История: heater(180)" in capsys.readouterr().out


def test_stats_mode_reports_counts_for_empty_input(app, capsys):
    source, _ = app
    source.write_text("[]", encoding="utf-8")
    assert main(["-i", str(source), "-m", "stats", "--temperature", "180"]) == 0
    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"ingredients": 0, "operations": 1}
    assert "[WARNING] Список ингредиентов пуст." in captured.err


def test_missing_input_exits_with_code_one(app, capsys):
    source, _ = app
    assert main(["-i", str(source.with_name("missing.json"))]) == 1
    assert "[ERROR] Не удалось прочитать" in capsys.readouterr().err


@pytest.mark.parametrize("thickness", ["0", "-1", "inf", "nan", "текст"])
def test_invalid_thickness_exits_with_code_two(thickness, app):
    source, _ = app
    with pytest.raises(SystemExit) as error:
        main(["-i", str(source), "--thickness", thickness])
    assert error.value.code == 2


@pytest.mark.parametrize("payload", [b'["', b'{"a": 1}', b'[1]', b'\xff'])
def test_invalid_input_exits_with_code_three(payload, app, capsys):
    source, _ = app
    source.write_bytes(payload)
    assert main(["-i", str(source)]) == 3
    assert "[ERROR] Некорректный входной файл" in capsys.readouterr().err


def test_verbose_switches_console_level_and_file_keeps_debug(app, capsys):
    source, log = app
    args = ["-i", str(source), "--temperature", "180"]
    assert main(args) == 0
    assert "[DEBUG]" not in capsys.readouterr().err
    first_log = log.read_text(encoding="utf-8")
    assert "[DEBUG] [heater(180)]" in first_log
    assert main([*args, "-v"]) == 0
    assert "[DEBUG] [heater(180)]" in capsys.readouterr().err
    assert log.read_text(encoding="utf-8").startswith(first_log)


def test_log_setup_failure_exits_with_code_two(app, caplog):
    source, log = app
    log.parent.write_text("файл вместо каталога", encoding="utf-8")
    assert main(["-i", str(source)]) == 2
    assert "Не удалось открыть журнал" in caplog.text


def test_module_entry_point_propagates_exit_status(app, monkeypatch):
    source, _ = app
    monkeypatch.setattr(sys, "argv", ["recipe_cli", "-i", str(source)])
    with pytest.raises(SystemExit) as error:
        runpy.run_module("recipe_cli", run_name="__main__")
    assert error.value.code == 0
