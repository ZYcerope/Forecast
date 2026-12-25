"""Verify that built Python distributions contain the requested package version."""
from __future__ import annotations

import argparse
from email.parser import Parser
from pathlib import Path
import re
import sys
import tarfile
import zipfile


def verify(dist: Path, version: str) -> list[str]:
    errors: list[str] = []
    wheels = sorted(dist.glob(f"forecast_update-{version}-*.whl"))
    sdists = sorted(dist.glob(f"forecast_update-{version}.tar.gz"))
    if len(wheels) != 1:
        errors.append(f"expected one wheel for {version}, found {len(wheels)}")
    if len(sdists) != 1:
        errors.append(f"expected one source distribution for {version}, found {len(sdists)}")

    for wheel in wheels:
        try:
            with zipfile.ZipFile(wheel) as archive:
                metadata_names = [
                    name for name in archive.namelist()
                    if name.endswith(".dist-info/METADATA")
                ]
                if len(metadata_names) != 1:
                    errors.append(f"{wheel.name}: expected exactly one METADATA file")
                    continue
                metadata = Parser().parsestr(archive.read(metadata_names[0]).decode("utf-8"))
                if metadata.get("Name") != "forecast-update":
                    errors.append(f"{wheel.name}: unexpected package name {metadata.get('Name')!r}")
                if metadata.get("Version") != version:
                    errors.append(f"{wheel.name}: unexpected version {metadata.get('Version')!r}")
                if "Forecast Update" not in metadata.get_payload():
                    errors.append(f"{wheel.name}: distribution description is missing")
        except (OSError, zipfile.BadZipFile, UnicodeDecodeError) as exc:
            errors.append(f"{wheel.name}: {exc}")

    for sdist in sdists:
        try:
            with tarfile.open(sdist, "r:gz") as archive:
                names = archive.getnames()
                if not any(name.endswith("/README.md") for name in names):
                    errors.append(f"{sdist.name}: README.md is missing")
                if any("/.env" in name or name.endswith(".sqlite3") for name in names):
                    errors.append(f"{sdist.name}: a local secret or database file was packaged")
        except (OSError, tarfile.TarError) as exc:
            errors.append(f"{sdist.name}: {exc}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=Path("dist"))
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"\d+\.\d+\.\d+\.\d+", args.version):
        parser.error("--version must contain four numeric components")
    errors = verify(args.dist, args.version)
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    print(f"distribution artifacts verified for {args.version}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
