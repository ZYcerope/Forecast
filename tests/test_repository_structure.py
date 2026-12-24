from pathlib import Path
import subprocess
import sys

def test_every_project_directory_has_documentation():
    root = Path(__file__).resolve().parents[1]
    result = subprocess.run(
        [sys.executable, str(root / "scripts" / "check_folder_docs.py")],
        cwd=root,
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr

def test_root_readme_is_not_modified_by_engineering_maintenance():
    root = Path(__file__).resolve().parents[1]
    readme = root / "README.md"
    assert readme.is_file()
    assert "## Overview" in readme.read_text(encoding="utf-8")
