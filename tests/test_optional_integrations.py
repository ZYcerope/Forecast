from __future__ import annotations

import pytest


def test_parquet_duckdb_polars_and_plotly_are_functional(tmp_path):
    pytest.importorskip("pyarrow")
    pytest.importorskip("duckdb")
    pytest.importorskip("polars")
    pytest.importorskip("plotly")
    import polars as pl

    from forecast_update.foundation import FoundationEngine
    from forecast_update.visualization import save_programme_html
    from forecast_update.warehouse import export_audit_parquet, query_audit_parquet
    from forecast_update.polars_bridge import read_polars_csv

    csv = tmp_path / "sample.csv"
    csv.write_text("date,target\n2026-01-01,1.0\n2026-01-02,2.0\n", encoding="utf-8")
    frame = read_polars_csv(csv, date_column="date", target_column="target")
    assert isinstance(frame, pl.DataFrame) and frame.height == 2

    engine = FoundationEngine(":memory:")
    try:
        engine.register_program(
            program_id="p", name="Pilot", period="2027", budget_limit="1000"
        )
        archive = export_audit_parquet(engine, tmp_path / "audit.parquet")
        assert archive.exists()
        assert query_audit_parquet(archive)[0]["n"] == 1
        html = save_programme_html(
            engine.programme_report("p"), tmp_path / "dashboard.html"
        )
        assert html.exists() and html.stat().st_size > 1000
    finally:
        engine.close()


def test_paged_audit_export_preserves_heterogeneous_payloads(tmp_path):
    pytest.importorskip("pyarrow")
    pytest.importorskip("duckdb")
    from forecast_update.warehouse import export_audit_parquet, query_audit_parquet

    events = []
    for sequence, payload in enumerate(
        [
            {"program_id": "a", "budget": "100"},
            {"proposal_id": "p-1", "risk": "high"},
            {"amendment_id": "am-1", "outcome": "approved"},
            {"actor_id": "reviewer", "role": "trustee"},
            {"revision": 3, "changed_fields": ["purpose"]},
        ],
        start=1,
    ):
        events.append(
            {
                "sequence": sequence,
                "event_id": f"event-{sequence}",
                "event_type": "test.event",
                "aggregate_id": f"aggregate-{sequence}",
                "payload_json": __import__("json").dumps(payload, sort_keys=True),
                "occurred_at": "2026-12-24T00:00:00+00:00",
                "previous_hash": "0" * 64,
                "event_hash": f"{sequence:064x}",
                "payload": payload,
            }
        )

    class PagedEngine:
        def list_audit_events(self, *, limit: int, offset: int):
            return events[offset : offset + limit]

    archive = export_audit_parquet(PagedEngine(), tmp_path / "paged-audit.parquet", batch_size=2)
    total = query_audit_parquet(
        archive,
        "SELECT COUNT(*) AS n FROM read_parquet(?)",
    )[0]["n"]
    assert total == 5


def test_benchmark_plotly_report_renders_model_fold_and_timing_evidence(tmp_path):
    pytest.importorskip("plotly")
    from forecast_update.visualization import save_benchmark_html

    report = {
        "benchmark_schema_version": 3,
        "holdout": {
            "prediction_interval": {"nominal_coverage": 0.9},
            "predictions": {
                "dates": ["2026-12-01", "2026-12-02", "2026-12-03"],
                "actual": [1.0, 2.0, 3.0],
                "point": [1.1, 1.9, 3.1],
                "lower": [0.5, 1.3, 2.5],
                "upper": [1.7, 2.5, 3.7],
            },
        },
        "models": {
            "lightgbm": {
                "fold_metrics": [
                    {"fold": 1, "metrics": {"mae": 1.25}},
                    {"fold": 2, "metrics": {"mae": 1.10}},
                ],
                "timing": {
                    "fit": {"median_seconds": 0.25},
                    "predict": {"median_seconds": 0.002},
                },
            },
            "xgboost": {
                "fold_metrics": [
                    {"fold": 1, "metrics": {"mae": 1.32}},
                    {"fold": 2, "metrics": {"mae": 1.18}},
                ],
                "timing": {
                    "fit": {"median_seconds": 0.30},
                    "predict": {"median_seconds": 0.003},
                },
            },
        },
    }
    output = save_benchmark_html(report, tmp_path / "benchmark.html")
    html = output.read_text(encoding="utf-8")
    assert output.exists() and output.stat().st_size > 1000
    assert "Forecast Update benchmark evidence" in html
    assert "Fold-level MAE" in html
    assert "Holdout forecast and empirical prediction interval" in html


def test_optuna_and_native_tree_importance_helpers():
    pytest.importorskip("optuna")
    import pandas as pd
    from sklearn.tree import DecisionTreeRegressor

    from forecast_update.data import make_series
    from forecast_update.explainability import tree_feature_importance_summary
    from forecast_update.tuning import tune_booster

    frame = make_series(rows=720, seed=11)
    columns = ["trend", "weekly_sin", "annual_sin", "promotion", "temperature", "regime"]
    features = frame[columns]
    target = frame["target"].to_numpy()
    model = DecisionTreeRegressor(max_depth=3, random_state=1).fit(features, target)
    result = tree_feature_importance_summary(model, features, max_rows=100)
    assert set(result.columns) == {"feature", "importance"}
    assert len(result) == features.shape[1]
    search = tune_booster(
        features,
        pd.Series(target),
        trials=1,
        n_splits=2,
        test_size=40,
        gap=14,
        min_train_size=300,
        selection_metric="rmse",
    )
    assert search["validation"]["holdout_used"] is False
    assert search["selection_metric"] == "rmse"
    assert search["objective"] == "mean_development_fold_rmse"
    assert search["trials_completed"] == 1
    assert len(search["best_fold_mae"]) == 2
    assert len(search["best_fold_rmse"]) == 2



def test_foundation_dashboard_uses_plotly_html_renderer(tmp_path):
    pytest.importorskip("plotly")
    from forecast_update.foundation import FoundationEngine
    from forecast_update.foundation.reporting import render_programme_dashboard

    engine = FoundationEngine(":memory:")
    try:
        engine.register_program(
            program_id="dashboard",
            name="Dashboard",
            period="2027",
            budget_limit="2500",
        )
        output = render_programme_dashboard(
            engine, "dashboard", tmp_path / "programme.html"
        )
        assert output.exists()
        assert output.stat().st_size > 1000
        html = output.read_text(encoding="utf-8")
        assert "Forecast Update programme oversight" in html
    finally:
        engine.close()
