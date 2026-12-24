import json
import sys
from timber.cli import main


def test_cli_prints_benchmark_json(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["timber", "benchmark", "--seed", "7"])
    from timber import cli
    monkeypatch.setattr(cli, "evaluate", lambda **kwargs: {"seed": kwargs["seed"], "status": "ok"})
    assert main() == 0
    assert json.loads(capsys.readouterr().out)["seed"] == 7


def test_cli_writes_an_atomic_json_report(monkeypatch, capsys, tmp_path):
    output = tmp_path / "reports" / "run.json"
    monkeypatch.setattr(sys, "argv", ["timber", "benchmark", "--seed", "9", "--output", str(output)])
    from timber import cli
    monkeypatch.setattr(cli, "evaluate", lambda **kwargs: {"seed": kwargs["seed"], "status": "ok"})
    assert main() == 0
    payload = json.loads(output.read_text(encoding="utf-8"))
    assert payload == {"seed": 9, "status": "ok"}
    assert not list(output.parent.glob("*.tmp"))
