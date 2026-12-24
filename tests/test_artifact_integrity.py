from __future__ import annotations

import json

import pytest

from timber.artifacts import verify_manifest, write_manifest


def test_manifest_detects_same_size_content_changes(tmp_path):
    artifact = tmp_path / "model.bin"
    artifact.write_bytes(b"alpha")
    manifest = write_manifest(tmp_path, ["model.bin"], metadata={"run_id": "audit-01"})
    assert verify_manifest(manifest)["valid"] is True

    artifact.write_bytes(b"bravo")
    verification = verify_manifest(manifest)
    assert verification["valid"] is False
    assert verification["failures"][0]["reason"] == "digest_mismatch"


def test_manifest_rejects_duplicate_and_external_inputs(tmp_path):
    artifact = tmp_path / "model.bin"
    artifact.write_bytes(b"weights")
    with pytest.raises(ValueError, match="duplicate"):
        write_manifest(tmp_path, ["model.bin", "model.bin"])
    with pytest.raises(ValueError, match="escapes"):
        write_manifest(tmp_path, [tmp_path.parent / "outside.bin"])


def test_manifest_rejects_non_finite_metadata(tmp_path):
    artifact = tmp_path / "model.bin"
    artifact.write_bytes(b"weights")
    with pytest.raises(ValueError, match="finite JSON"):
        write_manifest(tmp_path, ["model.bin"], metadata={"score": float("nan")})


def test_manifest_verification_rejects_unsafe_relative_paths(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_text(
        json.dumps({
            "schema_version": 1,
            "algorithm": "sha256",
            "metadata": {},
            "files": [{"path": "../outside", "size_bytes": 0, "sha256": "0" * 64}],
        }),
        encoding="utf-8",
    )
    result = verify_manifest(manifest)
    assert result["valid"] is False
    assert result["failures"][0]["reason"] == "unsafe_path"
