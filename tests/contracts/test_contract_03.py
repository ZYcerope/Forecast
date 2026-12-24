from timber.metrics import regression_metrics

def test_contract_03_metric_invariants():
    result = regression_metrics([1.0, 2.0, 4.0], [1.5, 1.5, 4.5])
    assert result["mae"] >= 0.0
    assert result["rmse"] >= result["mae"]
    assert result["rows"] == 3
