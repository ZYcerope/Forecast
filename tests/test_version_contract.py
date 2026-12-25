import pytest

from scripts.check_version import validate


def test_project_version_contract_and_release_tag():
    assert validate() == "0.3.0.0"
    assert validate("v0.3.0.0") == "0.3.0.0"


def test_project_version_contract_rejects_a_mismatched_tag():
    with pytest.raises(ValueError, match="does not match"):
        validate("v0.2.2.2")
