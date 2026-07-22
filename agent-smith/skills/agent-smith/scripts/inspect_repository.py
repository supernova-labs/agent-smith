#!/usr/bin/env python3
"""Inspect an Agent Skills repository without changing it."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


HARNESSES = ("claude", "codex", "cursor")
PLUGIN_MANIFESTS = {
    "claude": Path(".claude-plugin/plugin.json"),
    "codex": Path(".codex-plugin/plugin.json"),
    "cursor": Path(".cursor-plugin/plugin.json"),
}
MARKETPLACE_MANIFESTS = {
    "claude": Path(".claude-plugin/marketplace.json"),
    "codex": Path(".agents/plugins/marketplace.json"),
    "cursor": Path(".cursor-plugin/marketplace.json"),
}
PROJECT_SIGNALS = {
    "claude": (
        Path(".claude/skills"),
        Path(".claude/agents"),
        Path(".claude/settings.json"),
    ),
    "codex": (Path(".codex/agents"), Path(".codex/config.toml")),
    "cursor": (
        Path(".cursor/skills"),
        Path(".cursor/agents"),
        Path(".cursor/hooks.json"),
        Path(".cursor/rules"),
    ),
}


def find_repository_root(target: Path) -> tuple[Path, bool]:
    """Return the closest Git root, or the requested directory for a new repo."""
    current = target.expanduser().resolve()
    if current.is_file():
        current = current.parent
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate, True
    return current, False


def read_json(path: Path) -> tuple[Any | None, str | None]:
    try:
        return json.loads(path.read_text(encoding="utf-8")), None
    except (OSError, json.JSONDecodeError) as exc:
        return None, str(exc)


def _source_value(entry: dict[str, Any]) -> Any:
    source = entry.get("source")
    if isinstance(source, dict):
        return source.get("path") or source
    return source


def normalize_marketplace_plugins(
    root: Path, harness: str, data: Any
) -> list[dict[str, Any]]:
    if not isinstance(data, dict) or not isinstance(data.get("plugins"), list):
        return []

    plugins: list[dict[str, Any]] = []
    for position, raw in enumerate(data["plugins"]):
        if not isinstance(raw, dict):
            continue
        name = raw.get("name") or f"unnamed-{position}"
        source = _source_value(raw)
        local_path: str | None = None
        source_type = "external"
        is_local_path = isinstance(source, str) and (
            source.startswith("./")
            or (
                harness == "cursor"
                and "://" not in source
                and not source.startswith(("/", ".."))
            )
        )
        if is_local_path:
            # Claude and Codex require ./-prefixed local sources. Cursor's
            # marketplace schema uses bare repository-relative directories.
            candidate = (root / source).resolve()
            try:
                local_path = candidate.relative_to(root).as_posix()
                source_type = "local"
            except ValueError:
                source_type = "external"
        plugins.append(
            {
                "name": name,
                "harness": harness,
                "position": position,
                "sourceType": source_type,
                "path": local_path,
                "source": source,
                "managed": source_type == "local",
            }
        )
    return plugins


def _canonical_paths(topology: str) -> dict[str, str]:
    if topology == "project":
        return {
            "skills": ".agents/skills",
            "index": ".agent-smith/index.json",
        }
    return {"skills": "skills", "index": ".agent-smith/index.json"}


def inspect_repository(target: Path) -> dict[str, Any]:
    root, is_git_repository = find_repository_root(target)
    manifests: list[dict[str, Any]] = []
    invalid_manifests: list[dict[str, str]] = []
    marketplace_plugins: list[dict[str, Any]] = []

    marketplace_targets: list[str] = []
    for harness, relative in MARKETPLACE_MANIFESTS.items():
        path = root / relative
        if not path.is_file():
            continue
        marketplace_targets.append(harness)
        data, error = read_json(path)
        manifests.append(
            {"harness": harness, "kind": "marketplace", "path": relative.as_posix()}
        )
        if error:
            invalid_manifests.append({"path": relative.as_posix(), "error": error})
        else:
            marketplace_plugins.extend(
                normalize_marketplace_plugins(root, harness, data)
            )

    plugin_targets: list[str] = []
    for harness, relative in PLUGIN_MANIFESTS.items():
        path = root / relative
        if not path.is_file():
            continue
        plugin_targets.append(harness)
        _, error = read_json(path)
        manifests.append(
            {"harness": harness, "kind": "plugin", "path": relative.as_posix()}
        )
        if error:
            invalid_manifests.append({"path": relative.as_posix(), "error": error})

    if marketplace_targets:
        topology = "marketplace"
        detected_targets = marketplace_targets
    elif plugin_targets:
        topology = "plugin"
        detected_targets = plugin_targets
    else:
        topology = "project"
        detected_targets = [
            harness
            for harness, signals in PROJECT_SIGNALS.items()
            if any((root / signal).exists() for signal in signals)
        ]

    neutral_skills = (root / ".agents/skills").is_dir()
    ambiguous_targets: list[str] = []
    ambiguities: list[str] = []
    if topology == "project" and neutral_skills and not detected_targets:
        ambiguous_targets = ["codex", "cursor"]
        ambiguities.append(
            ".agents/skills is shared by Codex and Cursor and does not identify targets by itself"
        )

    by_name: dict[str, set[str]] = {}
    for plugin in marketplace_plugins:
        if plugin["path"]:
            by_name.setdefault(str(plugin["name"]), set()).add(str(plugin["path"]))
    conflicts = [
        {
            "type": "marketplace-source-conflict",
            "plugin": name,
            "paths": sorted(paths),
        }
        for name, paths in sorted(by_name.items())
        if len(paths) > 1
    ]
    if conflicts:
        ambiguities.append("one or more plugin names resolve to different local sources")

    evidence_paths = [entry["path"] for entry in manifests]
    for signals in PROJECT_SIGNALS.values():
        evidence_paths.extend(
            signal.as_posix() for signal in signals if (root / signal).exists()
        )
    if neutral_skills:
        evidence_paths.append(".agents/skills")

    legacy_paths = [
        relative
        for relative in (
            ".claude/agent-smith-index.json",
            "agent-smith-index.json",
        )
        if (root / relative).is_file()
    ]
    legacy_skills = (
        [".claude/skills"]
        if (root / ".claude/skills").is_dir() and not neutral_skills
        else []
    )
    try:
        repository_entries = [entry for entry in root.iterdir() if entry.name != ".git"]
    except OSError:
        repository_entries = []
    is_new = not repository_entries
    if not is_new and not evidence_paths:
        ambiguities.append("no harness target evidence was found in the existing repository")

    return {
        "root": str(root),
        "isGitRepository": is_git_repository,
        "isNew": is_new,
        "topology": topology,
        "detectedTargets": sorted(set(detected_targets), key=HARNESSES.index),
        "ambiguousTargets": ambiguous_targets,
        "requiresInput": is_new or not evidence_paths or bool(ambiguities),
        "ambiguities": ambiguities,
        "canonicalPaths": _canonical_paths(topology),
        "manifests": manifests,
        "invalidManifests": invalid_manifests,
        "marketplacePlugins": marketplace_plugins,
        "conflicts": conflicts,
        "legacy": {"indexes": legacy_paths, "skillRoots": legacy_skills},
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default=".")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    args = parser.parse_args()
    result = inspect_repository(Path(args.target))
    if args.json:
        print(json.dumps(result, indent=2, sort_keys=True))
    else:
        print(f"Root: {result['root']}")
        print(f"Topology: {result['topology']}")
        print(f"Targets: {', '.join(result['detectedTargets']) or 'not detected'}")
        if result["requiresInput"]:
            print("Input required: yes")
        for ambiguity in result["ambiguities"]:
            print(f"WARN: {ambiguity}")
        for conflict in result["conflicts"]:
            print(f"ERROR: {conflict['plugin']} resolves to {', '.join(conflict['paths'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
