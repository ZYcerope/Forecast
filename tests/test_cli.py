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
    assert capsys.readouterr().out.strip() == "0.3.0.0"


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



def test_cli_reads_bounded_csv_and_passes_feature_contract(monkeypatch, capsys, tmp_path):
    input_path = tmp_path / "source.csv"
    input_path.write_text(
        "timestamp,value,external\n"
        "2026-01-01,10,1.5\n"
        "2026-01-02,11,1.7\n"
        "2026-01-03,12,1.9\n"
        "2026-01-04,13,2.1\n"
        "2026-01-05,14,2.3\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "forecast-update",
            "benchmark",
            "--input-csv",
            str(input_path),
            "--date-column",
            "timestamp",
            "--target-column",
            "value",
            "--feature-columns",
            "external",
            "--n-splits",
            "2",
            "--test-size",
            "1",
            "--gap",
            "0",
            "--min-train-size",
            "2",
            "--holdout-size",
            "1",
            "--seasonal-period",
            "1",
            "--interval-alpha",
            "0.2",
        ],
    )
    from forecast_update import cli

    captured = {}

    def fake_evaluate(seed, **kwargs):
        captured["seed"] = seed
        captured.update(kwargs)
        return {"status": "ok"}

    monkeypatch.setattr(cli, "evaluate", fake_evaluate)
    main()

    assert captured["frame"].columns.tolist() == ["date", "target", "external"]
    assert captured["feature_columns"] == ["external"]
    assert captured["interval_alpha"] == 0.2
    assert captured["frame"]["date"].is_monotonic_increasing
    assert '"status": "ok"' in capsys.readouterr().out
