from __future__ import annotations

import importlib
import subprocess
import sys
from pathlib import Path

import forecast_quality_engine
import forecast_update
import timber


def test_canonical_namespace_and_compatibility_metadata():
    assert forecast_update.__version__ == "0.3.0.0"
    assert forecast_quality_engine.__version__ == forecast_update.__version__
    assert timber.__version__ == forecast_update.__version__
    assert forecast_update.__maintainer__ == "ZYcerope"


def test_all_import_paths_resolve_the_canonical_source_tree():
    canonical = importlib.import_module("forecast_update.validation")
    quality_compat = importlib.import_module("forecast_quality_engine.validation")
    legacy_compat = importlib.import_module("timber.validation")
    source_root = Path(forecast_update.__file__).resolve().parent
    assert Path(canonical.__file__).resolve().is_relative_to(source_root)
    assert Path(quality_compat.__file__).resolve() == Path(canonical.__file__).resolve()
    assert Path(legacy_compat.__file__).resolve() == Path(canonical.__file__).resolve()
    expected = canonical.expanding_window_folds(
        100, n_splits=2, test_size=10, gap=0, min_train_size=10
    )
    for module in (quality_compat, legacy_compat):
        actual = module.expanding_window_folds(
            100, n_splits=2, test_size=10, gap=0, min_train_size=10
        )
        assert [fold.to_dict() for fold in actual] == [fold.to_dict() for fold in expected]


def test_root_readme_uses_only_the_new_product_identity():
    root = Path(__file__).resolve().parents[1]
    content = (root / "README.md").read_text(encoding="utf-8")
    assert "# Forecast Update" in content
    assert "## Project at a glance" in content
    assert "0.3.0.0" in content
    assert "ZYcerope/Forecast" in content
    assert "timber" not in content.lower()


def test_optional_dependencies_are_not_eagerly_loaded():
    root = Path(__file__).resolve().parents[1]
    script = (
        "import sys; import forecast_update; "
        "assert 'plotly' not in sys.modules; "
        "assert 'optuna' not in sys.modules; "
        "assert 'duckdb' not in sys.modules; "
        "assert 'shap' not in sys.modules; "
        "assert 'forecast_update.warehouse' not in sys.modules"
    )
    result = subprocess.run(
        [sys.executable, "-c", script], cwd=root,
        capture_output=True, text=True, check=False
    )
    assert result.returncode == 0, result.stdout + result.stderr
