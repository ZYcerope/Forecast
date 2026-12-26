"""Validate the project version contract across Python and native metadata."""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]


def _read_version(path: Path, pattern: str, description: str) -> str:
    content = path.read_text(encoding="utf-8")
    match = re.search(pattern, content, flags=re.MULTILINE)
    if match is None:
        raise ValueError(f"cannot read {description} version from {path.relative_to(ROOT)}")
    return match.group(1)


def validate(expected_tag: str | None = None) -> str:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    version = project["project"]["version"]
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", version):
        raise ValueError("Python distribution version must use four numeric components")

    source_version = _read_version(
        ROOT / "src/forecast_update/_version.py",
        r'^__version__\s*=\s*["\']([^"\']+)["\']',
        "source",
    )
    citation_version = _read_version(
        ROOT / "CITATION.cff",
        r"^version:\s*([0-9.]+)\s*$",
        "citation",
    )
    rust_version = _read_version(
        ROOT / "native/rust/Cargo.toml",
        r'^version\s*=\s*["\']([^"\']+)["\']',
        "Rust crate",
    )
    julia_version = _read_version(
        ROOT / "native/julia/Project.toml",
        r'^version\s*=\s*"([0-9.]+)"\s*$',
        "Julia package",
    )
    cmake_version = _read_version(
        ROOT / "native/cpp/CMakeLists.txt",
        r"^project\(ForecastUpdateKernel VERSION ([0-9.]+) LANGUAGES CXX\)\s*$",
        "CMake project",
    )

    native_compatibility = ".".join(version.split(".")[:3])
    expected = {
        "source": (source_version, version),
        "citation": (citation_version, version),
        "CMake": (cmake_version, version),
        "Rust crate": (rust_version, native_compatibility),
        "Julia package": (julia_version, native_compatibility),
    }
    for name, (actual, required) in expected.items():
        if actual != required:
            raise ValueError(f"{name} version {actual} does not match expected {required}")

    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## {version} — 2026-12-25" not in changelog:
        raise ValueError("CHANGELOG.md must contain the dated version entry")
    if expected_tag is not None and expected_tag != f"v{version}":
        raise ValueError(f"tag {expected_tag!r} does not match v{version}")
    return version


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="optional Git tag to compare with the project version")
    args = parser.parse_args()
    try:
        version = validate(args.tag)
    except (OSError, KeyError, tomllib.TOMLDecodeError, ValueError) as exc:
        print(f"version check failed: {exc}", file=sys.stderr)
        return 1
    print(f"version contract valid: {version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
