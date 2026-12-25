"""Export all third-party project requirements for dependency auditing.

The generated file intentionally excludes the project itself. This allows
pip-audit to audit every core and optional third-party dependency before the
local source tree is installed as an editable package.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
OPTIONAL_GROUPS = ("dev", "security", "release", "lakehouse", "research", "visuals", "full")


def _requirement_name(specification: str) -> str:
    match = re.match(r"\s*([A-Za-z0-9][A-Za-z0-9._-]*)", specification)
    if match is None:
        raise ValueError(f"invalid dependency specification: {specification!r}")
    return re.sub(r"[-_.]+", "-", match.group(1)).lower()


def render_audit_requirements(project_file: Path | None = None) -> str:
    """Return a deduplicated requirements input assembled from pyproject.toml."""
    source = project_file or ROOT / "pyproject.toml"
    metadata = tomllib.loads(source.read_text(encoding="utf-8"))
    project = metadata["project"]
    project_name = _requirement_name(project["name"])
    requirements: dict[str, str] = {}

    specifications = list(project.get("dependencies", []))
    optional = project.get("optional-dependencies", {})
    for group in OPTIONAL_GROUPS:
        if group not in optional:
            raise ValueError(f"pyproject.toml is missing optional group {group!r}")
        specifications.extend(optional[group])

    for specification in specifications:
        name = _requirement_name(specification)
        if name == project_name:
            raise ValueError("audit requirements must not include the local project itself")
        previous = requirements.get(name)
        if previous is not None and previous != specification:
            raise ValueError(
                f"dependency {name!r} has conflicting declarations: "
                f"{previous!r} and {specification!r}"
            )
        requirements[name] = specification

    return "\n".join(requirements[name] for name in sorted(requirements)) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("/tmp/forecast-update-audit-requirements.txt"),
    )
    args = parser.parse_args()

    try:
        content = render_audit_requirements()
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(content, encoding="utf-8")
    except (OSError, KeyError, tomllib.TOMLDecodeError, ValueError) as exc:
        print(f"could not build audit requirements: {exc}", file=sys.stderr)
        return 1

    print(f"wrote {len(content.splitlines())} third-party requirements to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
