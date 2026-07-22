#!/usr/bin/env python3
"""Preview or write an Agent Smith index v1 to v2 migration."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from inspect_repository import inspect_repository, read_json


def legacy_index_path(root: Path) -> Path | None:
    for relative in (".claude/agent-smith-index.json", "agent-smith-index.json"):
        candidate = root / relative
        if candidate.is_file():
            return candidate
    return None


def migrate_index_data(data: dict[str, Any], inspection: dict[str, Any]) -> dict[str, Any]:
    components: list[dict[str, Any]] = []
    for component_type, entries in data.get("components", {}).items():
        if not isinstance(entries, list):
            continue
        singular = component_type[:-1] if component_type.endswith("s") else component_type
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            name = str(entry.get("name") or entry.get("event") or "unnamed")
            path = entry.get("path")
            component = {
                "id": f"{singular}:{name}",
                "type": singular,
                "name": name,
                "canonicalPath": path,
            }
            if entry.get("description"):
                component["description"] = entry["description"]
            components.append(component)
    adapters: list[dict[str, Any]] = []
    gaps: list[dict[str, Any]] = []
    for component in components:
        path = str(component.get("canonicalPath") or "")
        for harness in inspection["detectedTargets"]:
            status: str | None = None
            if component["type"] == "skill":
                if inspection["topology"] in {"plugin", "marketplace"}:
                    status = "shared"
                elif harness == "claude" and path.startswith(".claude/skills/"):
                    status = "native"
                elif harness in {"codex", "cursor"} and path.startswith(".agents/skills/"):
                    status = "shared"
            if status:
                adapters.append(
                    {
                        "componentId": component["id"],
                        "harness": harness,
                        "status": status,
                        "path": path,
                    }
                )
            else:
                gaps.append(
                    {
                        "componentId": component["id"],
                        "harness": harness,
                        "capability": "legacy-adapter",
                        "reason": "Index migration could not infer a truthful native adapter",
                        "status": "unacknowledged",
                    }
                )
    return {
        "schemaVersion": "2.0",
        "topology": inspection["topology"],
        "targets": inspection["detectedTargets"],
        "canonicalPaths": inspection["canonicalPaths"],
        "lastUpdated": datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z"),
        "components": components,
        "adapters": adapters,
        "gaps": gaps,
        "marketplaces": [
            {
                "harness": manifest["harness"],
                "manifestPath": manifest["path"],
                "plugins": [
                    plugin
                    for plugin in inspection["marketplacePlugins"]
                    if plugin["harness"] == manifest["harness"]
                ],
            }
            for manifest in inspection["manifests"]
            if manifest["kind"] == "marketplace"
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default=".")
    parser.add_argument("--write", action="store_true", help="Write .agent-smith/index.json")
    args = parser.parse_args()
    inspection = inspect_repository(Path(args.target))
    root = Path(inspection["root"])
    legacy = legacy_index_path(root)
    if legacy is None:
        raise SystemExit("No legacy Agent Smith index found")
    raw, error = read_json(legacy)
    if error or not isinstance(raw, dict):
        raise SystemExit(f"Cannot read {legacy}: {error or 'root is not an object'}")
    migrated = migrate_index_data(raw, inspection)
    rendered = json.dumps(migrated, indent=2, sort_keys=True) + "\n"
    if args.write:
        destination = root / ".agent-smith/index.json"
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
        print(destination)
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
