import sys

from timber.cli import main


def test_cli_prints_benchmark_json(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["forecast-update", "benchmark", "--seed", "7"])
    from timber import cli

    monkeypatch.setattr(cli, "evaluate", lambda seed, **kwargs: {"seed": seed, "status": "ok"})
    main()
    assert '"seed": 7' in capsys.readouterr().out


def test_cli_prints_version(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["forecast-update", "version"])
    main()
    assert capsys.readouterr().out.strip() == "0.2.2.2"


def test_cli_writes_output_atomically(monkeypatch, capsys, tmp_path):
    output = tmp_path / "reports" / "benchmark.json"
    monkeypatch.setattr(
        sys,
        "argv",
        ["forecast-update", "benchmark", "--seed", "11", "--output", str(output)],
    )
    from timber import cli

    monkeypatch.setattr(cli, "evaluate", lambda seed, **kwargs: {"seed": seed})
    main()
    assert output.read_text(encoding="utf-8") == '{\n  "seed": 11\n}\n'
    assert not output.with_name(output.name + ".tmp").exists()
    assert capsys.readouterr().out == ""
