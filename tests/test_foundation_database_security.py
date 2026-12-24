import os
import stat

import pytest

from timber.foundation import FoundationEngine
from timber.foundation.models import GovernanceError


def test_database_permissions_are_private_on_posix(tmp_path):
    path = tmp_path / "private.sqlite3"
    engine = FoundationEngine(path)
    try:
        engine.register_program(
            program_id="p", name="Private", period="2027", budget_limit="1000"
        )
    finally:
        engine.close()
    if os.name == "posix":
        assert stat.S_IMODE(path.stat().st_mode) == 0o600


def test_database_symlink_is_rejected(tmp_path):
    target = tmp_path / "real.sqlite3"
    target.touch()
    link = tmp_path / "linked.sqlite3"
    try:
        link.symlink_to(target)
    except OSError:
        pytest.skip("symlink creation is unavailable")
    with pytest.raises(GovernanceError, match="non-symlink"):
        FoundationEngine(link)


def test_audit_verification_remains_valid_across_multiple_events():
    engine = FoundationEngine(":memory:")
    try:
        for index in range(8):
            engine.register_program(
                program_id=f"p-{index}",
                name=f"Programme {index}",
                period="2027",
                budget_limit="1000",
            )
        verified = engine.verify_audit_chain()
        assert verified.valid
        assert verified.events_checked == 8
    finally:
        engine.close()
