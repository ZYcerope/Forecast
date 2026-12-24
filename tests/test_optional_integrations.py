from __future__ import annotations
import pytest

def test_parquet_duckdb_polars_and_plotly_are_functional(tmp_path):
    pytest.importorskip("pyarrow")
    pytest.importorskip("duckdb")
    pytest.importorskip("polars")
    pytest.importorskip("plotly")
    import polars as pl
    from timber.foundation import FoundationEngine
    from timber.warehouse import export_audit_parquet,query_audit_parquet
    from timber.visualization import save_programme_html
    csv=tmp_path/"sample.csv"
    csv.write_text("date,target\n2026-01-01,1.0\n2026-01-02,2.0\n")
    from timber.polars_bridge import read_polars_csv
    frame=read_polars_csv(csv,date_column="date",target_column="target")
    assert isinstance(frame,pl.DataFrame) and frame.height==2
    engine=FoundationEngine(":memory:")
    try:
        engine.register_program(program_id="p",name="Pilot",period="2027",budget_limit="1000")
        archive=export_audit_parquet(engine,tmp_path/"audit.parquet")
        assert archive.exists()
        assert query_audit_parquet(archive)[0]["n"]==1
        html=save_programme_html(engine.programme_report("p"),tmp_path/"dashboard.html")
        assert html.exists() and html.stat().st_size>1000
    finally:
        engine.close()

def test_optuna_and_shap_research_helpers():
    pytest.importorskip("optuna")
    pytest.importorskip("shap")
    import pandas as pd
    from sklearn.tree import DecisionTreeRegressor
    from timber.data import make_series
    from timber.explainability import tree_attribution_summary
    from timber.tuning import tune_booster
    frame=make_series(rows=720,seed=11)
    columns=["trend","weekly_sin","annual_sin","promotion","temperature","regime"]
    features=frame[columns]
    target=frame["target"].to_numpy()
    model=DecisionTreeRegressor(max_depth=3,random_state=1).fit(features,target)
    result=tree_attribution_summary(model,features,max_rows=100)
    assert set(result.columns)=={"feature","mean_abs_shap"}
    assert len(result)==features.shape[1]
    search=tune_booster(features,pd.Series(target),trials=1,n_splits=2,test_size=40,gap=14)
    assert search["holdout_used"] is False and search["trials"]==1
