from scripts.build_audit_requirements import render_audit_requirements


def test_audit_manifest_includes_core_and_optional_dependency_groups():
    lines = render_audit_requirements().splitlines()
    assert "numpy>=2.5.5,<3" in lines
    assert "hypothesis>=6.100,<7" in lines
    assert "bandit>=1.8,<2" in lines
    assert "pip-audit>=2.9,<3" in lines
    assert "duckdb>=2.0,<3" in lines
    assert "optuna>=5.1,<6" in lines
    assert "plotly>=7.2,<8" in lines
    assert not any(line.lower().startswith("forecast-update") for line in lines)


def test_audit_manifest_deduplicates_shared_optional_dependencies():
    lines = render_audit_requirements().splitlines()
    assert lines.count("duckdb>=2.0,<3") == 1
    assert lines.count("plotly>=7.2,<8") == 1
