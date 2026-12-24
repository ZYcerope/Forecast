# 22. Audit, data integrity, and records policy

## Purpose
This document defines the integrity model for the local governance and research workspace. Append-only and tamper-evident describe design controls; they do not promise that a privileged host administrator cannot alter the database.

## Event envelope
Each event includes a stable event identifier, event type, aggregate identifier, canonical JSON payload, UTC timestamp, previous-event hash, and current-event hash. Canonical JSON sorts keys and uses compact separators. SHA-256 is computed over event fields excluding the digest. The first event uses a fixed genesis value; every later event links to the prior digest.

## What the chain proves
A successful verification indicates that the records currently present in the database form a continuous chain under the implemented hash function. It can reveal accidental corruption or an edit that did not also rewrite all dependent hashes.

It does not prove the identity of the author, truth of the content, legal authority of a reviewer, eligibility of an applicant, or movement of money. SHA-256 is not a digital signature. The prototype does not store signing keys.

## Storage controls
SQLite writes use BEGIN IMMEDIATE with a bounded busy timeout. Foreign keys protect references. Immutable triggers reject direct updates and deletes against event rows, proposal decisions, conflict declarations, and amendment decisions.

Production use needs encrypted storage, least privilege, encrypted backups, retention schedules, independent audit exports, restore tests, alerting, key rotation, and separated application/storage administration. SQLite is not a distributed ledger.

## Analytical archive
The optional warehouse module exports event records to Parquet with PyArrow and provides analytical queries through DuckDB. Parquet files are copies, not the canonical record. Before relying on an archive, record export time, source database digest, event count, schema, and object version in an external manifest.

## Privacy and minimisation
Do not place identity documents, bank credentials, sensitive personal narratives, or unnecessary special-category data in proposal text or audit payloads. A production service should use controlled classifications, role-restricted detail, retention limits, and a privacy assessment.

## Incident response
If verification fails, stop routine approvals, preserve the database and host logs, record the software revision and export checksum, and open an incident record. Do not repair the original journal by editing rows. Recover from a separately retained, verified backup and retain the affected copy for investigation, subject to privacy and legal obligations.

## Reproducible archive checklist
- Capture a consistent database snapshot.
- Verify the journal against the snapshot.
- Export the bounded event journal to Parquet.
- Compute SHA-256 for the archive.
- Store the export and manifest in independently administered storage.
- Record software, Python, schema, export time, and row count.
- Test restoration and verify the restored journal.
