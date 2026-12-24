"""Portable SHA-256 manifests for reproducible experiment artifacts."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
from typing import Any

def _digest(path: Path) -> str:
    hasher = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            hasher.update(chunk)
    return hasher.hexdigest()

def write_manifest(
    root: str | Path,
    files: list[str | Path],
    *,
    destination: str | Path = "manifest.json",
    metadata: dict[str, Any] | None = None,
) -> Path:
    base = Path(root).expanduser().resolve()
    target = Path(destination)
    if not target.is_absolute():
        target = (base / target).resolve()
    records = []
    for value in files:
        path = (base / value).resolve()
        if not path.is_relative_to(base):
            raise ValueError(f"artifact path escapes manifest root: {value}")
        if not path.is_file():
            raise FileNotFoundError(path)
        records.append({
            "path": path.relative_to(base).as_posix(),
            "size_bytes": path.stat().st_size,
            "sha256": _digest(path),
        })
    if target == base or not target.parent.is_relative_to(base):
        raise ValueError("manifest destination must be inside the root directory")
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": 1,
        "algorithm": "sha256",
        "metadata": metadata or {},
        "files": sorted(records, key=lambda row: row["path"]),
    }
    target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return target

def verify_manifest(manifest_path: str | Path) -> dict[str, Any]:
    manifest = Path(manifest_path).expanduser().resolve()
    payload = json.loads(manifest.read_text(encoding="utf-8"))
    if payload.get("schema_version") != 1 or payload.get("algorithm") != "sha256":
        raise ValueError("unsupported manifest schema or digest algorithm")
    root = manifest.parent
    failures = []
    checked = 0
    for record in payload.get("files", []):
        relative = Path(record["path"])
        if relative.is_absolute() or ".." in relative.parts:
            failures.append({"path": record["path"], "reason": "unsafe_path"})
            continue
        candidate = (root / relative).resolve()
        if not candidate.is_relative_to(root):
            failures.append({"path": record["path"], "reason": "path_escape"})
        elif not candidate.is_file():
            failures.append({"path": record["path"], "reason": "missing"})
        elif candidate.stat().st_size != record["size_bytes"]:
            failures.append({"path": record["path"], "reason": "size_mismatch"})
        elif _digest(candidate) != record["sha256"]:
            failures.append({"path": record["path"], "reason": "digest_mismatch"})
        checked += 1
    return {
        "valid": not failures,
        "files_checked": checked,
        "failures": failures,
        "metadata": payload.get("metadata", {}),
    }
