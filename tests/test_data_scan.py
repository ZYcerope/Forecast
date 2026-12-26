import pytest


def _api():
    pl = pytest.importorskip("polars")
    from forecast_update.data import collect_dataset, scan_dataset

    return pl, collect_dataset, scan_dataset


def test_lazy_csv_scan_projects_columns_and_collects_in_streaming_mode(tmp_path):
    pl, collect_dataset, scan_dataset = _api()
    source = tmp_path / "sample.csv"
    source.write_text(
        "date,target,unused\n"
        "2026-01-01,1,10\n"
        "2026-01-02,2,11\n"
        "2026-01-03,3,12\n",
        encoding="utf-8",
    )
    query = scan_dataset(source, columns=("date", "target"), row_limit=2)
    result = collect_dataset(query, streaming=True)
    assert isinstance(query, pl.LazyFrame)
    assert result.columns == ["date", "target"]
    assert result.height == 2


def test_lazy_parquet_scan_and_invalid_projection(tmp_path):
    _, collect_dataset, scan_dataset = _api()
    source = tmp_path / "sample.parquet"
    pl = pytest.importorskip("polars")
    pl.DataFrame({"id": [1, 2, 3], "value": [10.0, 20.0, 30.0]}).write_parquet(source)
    result = collect_dataset(scan_dataset(source, columns=("id", "value")))
    assert result.height == 3
    with pytest.raises(ValueError, match="missing columns"):
        scan_dataset(source, columns=("absent",))
    with pytest.raises(ValueError, match="CSV or Parquet"):
        scan_dataset(tmp_path / "unsupported.json")


def test_lazy_scan_rejects_invalid_column_and_row_limit_values(tmp_path):
    _, _, scan_dataset = _api()
    source = tmp_path / "sample.csv"
    source.write_text("id,value\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sequence"):
        scan_dataset(source, columns="id")
    with pytest.raises(ValueError, match="row_limit"):
        scan_dataset(source, row_limit=0)
