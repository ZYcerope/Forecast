# Project scripts

Scripts in this directory support quality, release and demonstration workflows.

| Script | Responsibility | Command |
|---|---|---|
| check_folder_docs.py | Ensure active project directories have local documentation | python scripts/check_folder_docs.py |
| check_version.py | Verify version alignment across metadata and source | python scripts/check_version.py |
| verify_dist.py | Validate wheel/sdist names and release metadata | python scripts/verify_dist.py --version 0.2.2.2 |
| run_demo.py | Run a deterministic benchmark demonstration | python scripts/run_demo.py |

Scripts must be safe to import, deterministic where practical, and explicit when they modify or create files. Release scripts must validate inputs and fail closed rather than publish partial artifacts.
