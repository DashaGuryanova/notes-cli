"""Тесты точки входа: парсер, коды выхода, все три режима."""
import argparse
import json

import main as cli


def make_args(**kw):
    defaults = dict(input="data/notes.json", output=None, mode="process",
                    tag=None, keyword=None, after_date=None, verbose=False)
    defaults.update(kw)
    return argparse.Namespace(**defaults)


def test_parser_parses_all_flags():
    args = cli.build_parser().parse_args(
        ["-i", "data/notes.json", "--mode", "process", "--tag", "работа", "-v"]
    )
    assert args.input == "data/notes.json"
    assert args.mode == "process"
    assert args.tag == "работа"
    assert args.verbose is True


def test_parser_rejects_bad_mode():
    try:
        cli.build_parser().parse_args(["-i", "x.json", "--mode", "wrong"])
    except SystemExit as exc:
        assert exc.code == 2


def test_run_missing_file_returns_1(tmp_path):
    assert cli.run(make_args(input=str(tmp_path / "no.json"))) == 1


def test_run_bad_json_returns_2(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{broken", encoding="utf-8")
    assert cli.run(make_args(input=str(path), mode="stats")) == 2


def test_run_non_dict_items_returns_2(tmp_path):
    path = tmp_path / "items.json"
    path.write_text("[1, 2, 3]", encoding="utf-8")
    assert cli.run(make_args(input=str(path), mode="stats")) == 2


def test_run_process_writes_output(tmp_path):
    out = tmp_path / "out.json"
    code = cli.run(make_args(mode="process", tag="работа", output=str(out)))
    assert code == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert len(data) == 2


def test_run_process_without_filters_keeps_all(tmp_path):
    out = tmp_path / "out.json"
    assert cli.run(make_args(mode="process", output=str(out))) == 0
    assert len(json.loads(out.read_text(encoding="utf-8"))) == 4


def test_run_analyze_prints_json_and_duplicates(capsys):
    code = cli.run(make_args(mode="analyze", keyword="проект"))
    out = capsys.readouterr().out
    parsed = json.loads(out)
    assert code == 0
    assert len(parsed["found"]) == 2
    assert parsed["duplicates"] == ["идеи для проекта"]


def test_run_stats_prints_stats(capsys):
    code = cli.run(make_args(mode="stats", after_date="2026-11-01"))
    parsed = json.loads(capsys.readouterr().out)
    assert code == 0
    assert parsed["stats_by_dates"]["total"] == 2


def test_run_empty_stats(capsys):
    code = cli.run(make_args(mode="stats", tag="спорт"))
    parsed = json.loads(capsys.readouterr().out)
    assert code == 0
    assert parsed["stats_by_dates"]["total"] == 0
