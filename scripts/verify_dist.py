"""Verify that the built Python distributions contain the canonical package API."""
from __future__ import annotations

import argparse
from configparser import ConfigParser, Error as ConfigParserError
from email.parser import Parser
from pathlib import Path
import re
import sys
import tarfile
import zipfile

REQUIRED_MODULES = {
    "forecast_update/__init__.py",
    "forecast_update/_version.py",
    "forecast_update/data/scan.py",
    "forecast_update/api.py",
    "forecast_update/cli.py",
    "forecast_update/metrics.py",
    "forecast_update/training.py",
    "forecast_update/uncertainty.py",
    "forecast_update/validation.py",
    "forecast_update/data/loaders/csv.py",
    "forecast_update/experiments/registry.py",
    "forecast_update/foundation/api.py",
    "forecast_update/foundation/cli.py",
    "forecast_update/foundation/engine.py",
}
REQUIRED_ENTRY_POINTS = {
    "forecast-update": "forecast_update.cli:main",
    "forecast-update-foundation": "forecast_update.foundation.cli:main",
}


def _verify_wheel(wheel: Path, version: str) -> list[str]:
    errors: list[str] = []
    try:
        with zipfile.ZipFile(wheel) as archive:
            names = set(archive.namelist())
            missing = sorted(REQUIRED_MODULES - names)
            if missing:
                errors.append(f"{wheel.name}: missing canonical modules: {', '.join(missing)}")

            metadata_names = sorted(
                name for name in names if name.endswith(".dist-info/METADATA")
            )
            if len(metadata_names) != 1:
                errors.append(f"{wheel.name}: expected exactly one METADATA file")
            else:
                metadata = Parser().parsestr(
                    archive.read(metadata_names[0]).decode("utf-8")
                )
                if metadata.get("Name") != "forecast-update":
                    errors.append(
                        f"{wheel.name}: unexpected package name {metadata.get('Name')!r}"
                    )
                if metadata.get("Version") != version:
                    errors.append(
                        f"{wheel.name}: unexpected version {metadata.get('Version')!r}"
                    )
                if "Forecast Update" not in metadata.get_payload():
                    errors.append(f"{wheel.name}: distribution description is missing")

            entry_names = sorted(
                name for name in names if name.endswith(".dist-info/entry_points.txt")
            )
            if len(entry_names) != 1:
                errors.append(f"{wheel.name}: expected one entry_points.txt")
            else:
                parser = ConfigParser()
                parser.optionxform = str
                try:
                    parser.read_string(archive.read(entry_names[0]).decode("utf-8"))
                    scripts = dict(parser.items("console_scripts"))
                    for name, target in REQUIRED_ENTRY_POINTS.items():
                        if scripts.get(name) != target:
                            errors.append(
                                f"{wheel.name}: console script {name!r} must target {target!r}"
                            )
                except (UnicodeDecodeError, ConfigParserError) as exc:
                    errors.append(f"{wheel.name}: invalid entry_points.txt: {exc}")

            legacy_implementation = {
                "timber/training.py",
                "timber/metrics.py",
                "timber/validation.py",
                "forecast_quality_engine/training.py",
            }
            leaked = sorted(legacy_implementation & names)
            if leaked:
                errors.append(
                    f"{wheel.name}: duplicate implementation found in compatibility namespace: "
                    + ", ".join(leaked)
                )
            for shim in ("timber/__init__.py", "forecast_quality_engine/__init__.py"):
                if shim not in names:
                    errors.append(f"{wheel.name}: expected compatibility shim {shim!r}")
    except (OSError, zipfile.BadZipFile, UnicodeDecodeError) as exc:
        errors.append(f"{wheel.name}: {exc}")
    return errors


def _verify_sdist(sdist: Path) -> list[str]:
    errors: list[str] = []
    try:
        with tarfile.open(sdist, "r:gz") as archive:
            names = set(archive.getnames())
            if not any(name.endswith("/README.md") for name in names):
                errors.append(f"{sdist.name}: README.md is missing")
            if not any(name.endswith("/src/forecast_update/validation.py") for name in names):
                errors.append(f"{sdist.name}: canonical Python package source is missing")
            if any(
                "/.env" in name
                or name.endswith(".sqlite3")
                or "__pycache__" in name
                or name.endswith(".pyc")
                for name in names
            ):
                errors.append(f"{sdist.name}: local secrets, databases, or caches were packaged")
            if any(
                name.endswith("/src/timber/training.py")
                or name.endswith("/src/timber/metrics.py")
                for name in names
            ):
                errors.append(f"{sdist.name}: duplicate legacy implementation was packaged")
    except (OSError, tarfile.TarError) as exc:
        errors.append(f"{sdist.name}: {exc}")
    return errors


def verify(dist: Path, version: str) -> list[str]:
    """Validate artifact counts, package contents, metadata and safety boundaries."""
    errors: list[str] = []
    wheels = sorted(dist.glob(f"forecast_update-{version}-*.whl"))
    sdists = sorted(dist.glob(f"forecast_update-{version}.tar.gz"))
    if len(wheels) != 1:
        errors.append(f"expected one wheel for {version}, found {len(wheels)}")
    if len(sdists) != 1:
        errors.append(f"expected one source distribution for {version}, found {len(sdists)}")
    for wheel in wheels:
        errors.extend(_verify_wheel(wheel, version))
    for sdist in sdists:
        errors.extend(_verify_sdist(sdist))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", args.version):
        parser.error("--version must use four numeric components")
    errors = verify(args.dist, args.version)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"wheel and source distribution verified for forecast-update {args.version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
