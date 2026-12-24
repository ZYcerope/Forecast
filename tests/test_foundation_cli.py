import sys
from timber.foundation.cli import main

def test_cli_initialises_database_and_serialises_status(monkeypatch,capsys,tmp_path):
    database=tmp_path/"foundation.sqlite3"
    monkeypatch.setattr(sys,"argv",["timber-foundation","--database",str(database),"init"])
    main()
    assert database.exists()
    assert '"status": "ready"' in capsys.readouterr().out
