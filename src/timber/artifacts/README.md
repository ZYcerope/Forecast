# Artifact integrity

The artifact package writes portable JSON manifests containing relative paths, byte sizes, SHA-256 digests, and caller-supplied run metadata. Verification checks the files against that manifest. The manifest is a local integrity record, not a digital signature or trusted remote attestation.
