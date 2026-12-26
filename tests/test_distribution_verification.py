from __future__ import annotations

from email.message import EmailMessage
from pathlib import Path
import tarfile
import zipfile

from scripts.verify_dist import verify


VERSION = "0.3.0.0"
MODULES = {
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


def _build_valid_artifacts(dist: Path) -> None:
    dist.mkdir()
    wheel = dist / f"forecast_update-{VERSION}-py3-none-any.whl"
    metadata = EmailMessage()
    metadata["Metadata-Version"] = "2.4"
    metadata["Name"] = "forecast-update"
    metadata["Version"] = VERSION
    metadata.set_content("Forecast Update distribution")
    entries = (
        "[console_scripts]\n"
        "forecast-update = forecast_update.cli:main\n"
        "forecast-update-foundation = forecast_update.foundation.cli:main\n"
    )
    with zipfile.ZipFile(wheel, "w") as archive:
        for name in MODULES | {
            "timber/__init__.py",
            "forecast_quality_engine/__init__.py",
        }:
            archive.writestr(name, "")
        archive.writestr(
            f"forecast_update-{VERSION}.dist-info/METADATA",
            metadata.as_string(),
        )
        archive.writestr(
            f"forecast_update-{VERSION}.dist-info/entry_points.txt",
            entries,
        )

    sdist = dist / f"forecast_update-{VERSION}.tar.gz"
    import io

    with tarfile.open(sdist, "w:gz") as archive:
        for name in (
            "README.md",
            "src/forecast_update/validation.py",
            "pyproject.toml",
        ):
            data = b"fixture\n"
            info = tarfile.TarInfo(f"forecast_update-{VERSION}/{name}")
            info.size = len(data)
            archive.addfile(info, io.BytesIO(data))


def test_distribution_verifier_accepts_complete_artifacts(tmp_path):
    dist = tmp_path / "dist"
    _build_valid_artifacts(dist)
    assert verify(dist, VERSION) == []


def test_distribution_verifier_rejects_missing_core_api(tmp_path):
    dist = tmp_path / "dist"
    _build_valid_artifacts(dist)
    wheel = next(dist.glob("*.whl"))
    rewritten = wheel.with_suffix(".rewritten.whl")
    with zipfile.ZipFile(wheel) as source, zipfile.ZipFile(rewritten, "w") as target:
        for item in source.infolist():
            if item.filename == "forecast_update/validation.py":
                continue
            target.writestr(item, source.read(item.filename))
    wheel.unlink()
    rewritten.rename(wheel)

    errors = verify(dist, VERSION)
    assert any("validation.py" in error for error in errors)


def test_distribution_verifier_rejects_legacy_implementation_duplication(tmp_path):
    dist = tmp_path / "dist"
    _build_valid_artifacts(dist)
    wheel = next(dist.glob("*.whl"))
    with zipfile.ZipFile(wheel, "a") as archive:
        archive.writestr("timber/training.py", "duplicate implementation")
    errors = verify(dist, VERSION)
    assert any("duplicate implementation" in error for error in errors)
