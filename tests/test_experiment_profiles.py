from pathlib import Path

from timber.experiments.registry import load_profile


ROOT = Path(__file__).resolve().parents[1]


def test_lightgbm_and_xgboost_profiles_are_valid_and_deterministic():
    lightgbm = load_profile(ROOT / "configs/experiments/forecast-update-lightgbm.json")
    xgboost = load_profile(ROOT / "configs/experiments/forecast-update-xgboost.json")

    assert lightgbm.model == "lightgbm"
    assert xgboost.model == "xgboost"
    assert lightgbm.validation["folds"] == 8
    assert xgboost.validation["test_size"] == 90
    assert len(lightgbm.digest) == 64
    assert len(xgboost.digest) == 64
    assert load_profile(
        ROOT / "configs/experiments/forecast-update-lightgbm.json"
    ).digest == lightgbm.digest


def test_profiles_have_distinct_configuration_digests():
    lightgbm = load_profile(ROOT / "configs/experiments/forecast-update-lightgbm.json")
    xgboost = load_profile(ROOT / "configs/experiments/forecast-update-xgboost.json")
    assert lightgbm.digest != xgboost.digest
