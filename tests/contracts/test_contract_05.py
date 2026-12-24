import pytest
from timber.foundation import GovernanceError
from tests.contracts.conftest import submit

def test_programme_category_allowlist_is_enforced(engine):
    with pytest.raises(GovernanceError,match="category"):
        submit(engine,category="unlisted")
