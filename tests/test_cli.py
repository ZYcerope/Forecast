import sys
from timber.cli import main

def test_cli_prints_benchmark_json(monkeypatch,capsys):
    monkeypatch.setattr(sys,"argv",["timber","benchmark","--seed","7"])
    # The CLI's output is JSON; its training entry point is exercised in test_training.
    from timber import cli
    monkeypatch.setattr(cli,"evaluate",lambda seed:{"seed":seed,"status":"ok"})
    main()
    assert '"seed": 7' in capsys.readouterr().out
