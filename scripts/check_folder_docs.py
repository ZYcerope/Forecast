"""Fail when a project directory has no explanatory README."""
from __future__ import annotations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IGNORED = {
    ".git", ".github", ".venv", "venv", "__pycache__", ".pytest_cache",
    ".ruff_cache", "build", "target", "dist", "node_modules",
}

def main() -> int:
    missing = []
    for folder in sorted(path for path in ROOT.rglob("*") if path.is_dir()):
        relative = folder.relative_to(ROOT)
        if any(part in IGNORED for part in relative.parts):
            continue
        if not (folder / "README.md").is_file():
            missing.append(relative.as_posix())
    if missing:
        print("Directories missing README.md:")
        for name in missing:
            print(f" - {name}")
        return 1
    print("All project directories contain a README.md.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
