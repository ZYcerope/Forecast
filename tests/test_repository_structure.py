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


def test_root_readme_contains_the_current_project_overview():
    root = Path(__file__).resolve().parents[1]
    readme = root / "README.md"
    content = readme.read_text(encoding="utf-8")
    assert "# Forecast Update" in content
    assert "## Project at a glance" in content
    assert "0.2.2.2" in content
    assert "github.com/ZYcerope/Forecast" in content


def test_root_readme_mentions_release_not_yet_published():
    root = Path(__file__).resolve().parents[1]
    content = (root / "README.md").read_text(encoding="utf-8")
    assert "not yet published" in content
