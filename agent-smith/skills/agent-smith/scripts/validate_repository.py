#!/usr/bin/env python3
"""Validate Agent Smith project, plugin, and marketplace repositories."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any, Iterable

from inspect_repository import HARNESSES, PLUGIN_MANIFESTS, inspect_repository, read_json


PORTABLE_SKILL_FIELDS = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}


def directory_hash(path: Path) -> str:
    digest = hashlib.sha256()
    for file_path in sorted(p for p in path.rglob("*") if p.is_file()):
        digest.update(file_path.relative_to(path).as_posix().encode())
        digest.update(b"\0")
        digest.update(file_path.read_bytes())
        digest.update(b"\0")
    return digest.hexdigest()


def parse_frontmatter(path: Path) -> tuple[dict[str, str], str | None]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return {}, str(exc)
    if not lines or lines[0].strip() != "---":
        return {}, "missing YAML frontmatter"
    try:
        end = next(i for i, line in enumerate(lines[1:], 1) if line.strip() == "---")
    except StopIteration:
        return {}, "unterminated YAML frontmatter"
    values: dict[str, str] = {}
    for line in lines[1:end]:
        match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if match:
            values[match.group(1)] = match.group(2).strip().strip('"\'')
    return values, None


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.ok: list[str] = []

    def error(self, message: str) -> None:
        self.errors.append(message)

    def warn(self, message: str) -> None:
        self.warnings.append(message)

    def success(self, message: str) -> None:
        self.ok.append(message)

    def as_dict(self) -> dict[str, Any]:
        return {
            "valid": not self.errors,
            "errors": self.errors,
            "warnings": self.warnings,
            "checks": self.ok,
        }


def skill_roots(root: Path, inspection: dict[str, Any]) -> list[Path]:
    roots: list[Path] = []
    topology = inspection["topology"]
    if topology == "project":
        for relative in (".agents/skills", ".claude/skills", ".cursor/skills", ".codex/skills"):
            path = root / relative
            if path.is_dir():
                roots.append(path)
    elif topology == "plugin":
        if (root / "skills").is_dir():
            roots.append(root / "skills")
    else:
        for plugin in inspection["marketplacePlugins"]:
            if plugin["managed"] and plugin["path"]:
                candidate = root / plugin["path"] / "skills"
                if candidate.is_dir() and candidate not in roots:
                    roots.append(candidate)
    return roots


def iter_skill_files(roots: Iterable[Path]) -> Iterable[Path]:
    seen: set[Path] = set()
    for root in roots:
        for skill_file in sorted(root.glob("*/SKILL.md")):
            resolved = skill_file.resolve()
            if resolved not in seen:
                seen.add(resolved)
                yield skill_file


def validate_skills(root: Path, inspection: dict[str, Any], report: Report) -> None:
    targets = inspection["detectedTargets"]
    files = list(iter_skill_files(skill_roots(root, inspection)))
    for skill_file in files:
        values, error = parse_frontmatter(skill_file)
        label = skill_file.relative_to(root).as_posix()
        if error:
            report.error(f"{label}: {error}")
            continue
        name = values.get("name")
        description = values.get("description")
        if not name:
            report.error(f"{label}: missing required name")
        elif name != skill_file.parent.name:
            report.error(f"{label}: name must match directory {skill_file.parent.name}")
        if not description:
            report.error(f"{label}: missing required description")
        if len(targets) > 1:
            extensions = sorted(set(values) - PORTABLE_SKILL_FIELDS)
            if extensions:
                report.warn(
                    f"{label}: harness-specific frontmatter in shared skill: {', '.join(extensions)}"
                )
        line_count = len(skill_file.read_text(encoding="utf-8").splitlines())
        if line_count > 500:
            report.error(f"{label}: {line_count} lines exceeds the 500-line limit")
        skill_directory = skill_file.parent.resolve()
        body = skill_file.read_text(encoding="utf-8")
        for link in re.findall(r"\[[^\]]+\]\(([^)]+)\)", body):
            link = link.strip().split("#", 1)[0]
            if not link or "://" in link or link.startswith(("mailto:", "#")):
                continue
            referenced = (skill_file.parent / link).resolve()
            try:
                referenced.relative_to(skill_directory)
            except ValueError:
                report.error(f"{label}: reference escapes skill directory: {link}")
                continue
            if not referenced.exists():
                report.error(f"{label}: referenced file does not exist: {link}")
    report.success(f"validated {len(files)} unique skill(s)")


def validate_project_adapters(root: Path, inspection: dict[str, Any], report: Report) -> None:
    canonical_root = root / ".agents/skills"
    if not canonical_root.is_dir() or "claude" not in inspection["detectedTargets"]:
        return
    claude_root = root / ".claude/skills"
    for canonical in sorted(p for p in canonical_root.iterdir() if p.is_dir()):
        adapter = claude_root / canonical.name
        label = adapter.relative_to(root).as_posix()
        if not adapter.exists() and not adapter.is_symlink():
            report.error(f"{label}: missing Claude adapter")
            continue
        if adapter.is_symlink():
            try:
                if adapter.resolve(strict=True) != canonical.resolve(strict=True):
                    report.error(f"{label}: symlink does not resolve to canonical skill")
                else:
                    report.success(f"{label}: symlink matches canonical skill")
            except OSError as exc:
                report.error(f"{label}: broken symlink ({exc})")
        elif adapter.is_dir():
            if directory_hash(adapter) != directory_hash(canonical):
                report.error(f"{label}: copied adapter has drifted from canonical skill")
            else:
                report.warn(f"{label}: copied adapter is in sync; symlink is preferred")


def validate_symlink_boundaries(root: Path, roots: Iterable[Path], report: Report) -> None:
    real_root = root.resolve()
    for skills_root in roots:
        if not skills_root.exists():
            continue
        for entry in skills_root.iterdir():
            if not entry.is_symlink():
                continue
            try:
                resolved = entry.resolve(strict=True)
            except OSError as exc:
                report.error(f"{entry.relative_to(root)}: broken symlink ({exc})")
                continue
            try:
                resolved.relative_to(real_root)
            except ValueError:
                report.error(f"{entry.relative_to(root)}: symlink escapes repository")


def validate_manifests(root: Path, inspection: dict[str, Any], report: Report) -> None:
    identities: list[tuple[str, str, str]] = []
    plugin_skill_paths: list[tuple[str, Path]] = []
    for manifest in inspection["manifests"]:
        path = root / manifest["path"]
        data, error = read_json(path)
        if error:
            report.error(f"{manifest['path']}: invalid JSON ({error})")
            continue
        if not isinstance(data, dict):
            report.error(f"{manifest['path']}: root must be an object")
            continue
        if not data.get("name"):
            report.error(f"{manifest['path']}: missing name")
        if manifest["kind"] == "plugin":
            if not data.get("version"):
                report.error(f"{manifest['path']}: missing version")
            identities.append(
                (str(data.get("name", "")), str(data.get("version", "")), manifest["path"])
            )
            skill_value = data.get("skills", "./skills/")
            if not isinstance(skill_value, str):
                report.error(f"{manifest['path']}: skills must be a relative path")
            else:
                resolved_skills = (root / skill_value).resolve()
                try:
                    resolved_skills.relative_to(root.resolve())
                except ValueError:
                    report.error(f"{manifest['path']}: skills path escapes plugin root")
                else:
                    if not resolved_skills.is_dir():
                        report.error(f"{manifest['path']}: skills path does not exist: {skill_value}")
                    plugin_skill_paths.append((manifest["path"], resolved_skills))
        elif not isinstance(data.get("plugins"), list):
            report.error(f"{manifest['path']}: missing plugins array")
        else:
            validate_marketplace_shape(
                str(manifest["harness"]), manifest["path"], data, report
            )
    if identities:
        names = {item[0] for item in identities}
        versions = {item[1] for item in identities}
        if len(names) > 1:
            report.error("plugin manifests disagree on name")
        if len(versions) > 1:
            report.error("plugin manifests disagree on version")
        if len({path for _, path in plugin_skill_paths}) > 1:
            report.error("plugin manifests do not resolve to the same skills directory")
        report.success(f"validated {len(identities)} plugin manifest(s)")
    for conflict in inspection["conflicts"]:
        report.error(
            f"marketplace plugin {conflict['plugin']} resolves to multiple paths: "
            + ", ".join(conflict["paths"])
        )
    for plugin in inspection["marketplacePlugins"]:
        if not plugin["managed"]:
            report.warn(
                f"{plugin['harness']} marketplace plugin {plugin['name']} is external and was not inspected"
            )


def validate_marketplace_shape(
    harness: str, manifest_path: str, data: dict[str, Any], report: Report
) -> None:
    if not data.get("name"):
        report.error(f"{manifest_path}: missing marketplace name")
    for position, entry in enumerate(data.get("plugins", [])):
        label = f"{manifest_path}: plugins[{position}]"
        if not isinstance(entry, dict):
            report.error(f"{label} must be an object")
            continue
        if not entry.get("name"):
            report.error(f"{label}: missing name")
        source = entry.get("source")
        if harness == "codex":
            if not isinstance(source, dict):
                report.error(f"{label}: Codex source must be an object")
            elif source.get("source") == "local":
                path = source.get("path")
                if not isinstance(path, str) or not path.startswith("./"):
                    report.error(f"{label}: local Codex source.path must start with ./")
            policy = entry.get("policy")
            if not isinstance(policy, dict):
                report.error(f"{label}: Codex policy is required")
            else:
                if policy.get("installation") not in {
                    "NOT_AVAILABLE",
                    "AVAILABLE",
                    "INSTALLED_BY_DEFAULT",
                }:
                    report.error(f"{label}: invalid Codex installation policy")
                if policy.get("authentication") not in {"ON_INSTALL", "ON_USE"}:
                    report.error(f"{label}: invalid Codex authentication policy")
            if not isinstance(entry.get("category"), str):
                report.error(f"{label}: Codex category is required")
        elif harness == "cursor":
            if not isinstance(source, str) or not source:
                report.error(f"{label}: Cursor source must be a non-empty string")
        elif not isinstance(source, (str, dict)):
            report.error(f"{label}: Claude source must be a string or object")


def validate_marketplace_plugins(
    root: Path, inspection: dict[str, Any], report: Report
) -> None:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for plugin in inspection["marketplacePlugins"]:
        if plugin["managed"] and plugin["path"]:
            grouped.setdefault(str(plugin["path"]), []).append(plugin)

    for relative_path, entries in sorted(grouped.items()):
        plugin_root = root / relative_path
        if not plugin_root.is_dir():
            report.error(f"marketplace plugin directory does not exist: {relative_path}")
            continue
        identities: list[tuple[str, str, str]] = []
        skill_paths: set[Path] = set()
        for entry in entries:
            harness = str(entry["harness"])
            manifest_relative = PLUGIN_MANIFESTS[harness]
            manifest_path = plugin_root / manifest_relative
            label = f"{relative_path}/{manifest_relative.as_posix()}"
            if not manifest_path.is_file():
                report.error(
                    f"{label}: missing manifest required by {harness} marketplace entry"
                )
                continue
            data, error = read_json(manifest_path)
            if error or not isinstance(data, dict):
                report.error(f"{label}: invalid JSON ({error or 'root is not an object'})")
                continue
            name = str(data.get("name", ""))
            version = str(data.get("version", ""))
            if not name:
                report.error(f"{label}: missing name")
            if not version:
                report.error(f"{label}: missing version")
            if name and name != str(entry["name"]):
                report.error(
                    f"{label}: manifest name {name} differs from marketplace name {entry['name']}"
                )
            identities.append((name, version, label))
            skills_value = data.get("skills", "./skills/")
            if not isinstance(skills_value, str):
                report.error(f"{label}: skills must be a relative path")
                continue
            resolved_skills = (plugin_root / skills_value).resolve()
            try:
                resolved_skills.relative_to(plugin_root.resolve())
            except ValueError:
                report.error(f"{label}: skills path escapes plugin root")
                continue
            if not resolved_skills.is_dir():
                report.error(f"{label}: skills path does not exist: {skills_value}")
            skill_paths.add(resolved_skills)

        if len({name for name, _, _ in identities}) > 1:
            report.error(f"{relative_path}: native plugin manifests disagree on name")
        if len({version for _, version, _ in identities}) > 1:
            report.error(f"{relative_path}: native plugin manifests disagree on version")
        if len(skill_paths) > 1:
            report.error(
                f"{relative_path}: native plugin manifests do not share one skills directory"
            )
        report.success(
            f"validated marketplace plugin {relative_path} for {len(entries)} target(s)"
        )


def validate_index(root: Path, inspection: dict[str, Any], report: Report) -> None:
    index_path = root / ".agent-smith/index.json"
    for legacy in inspection["legacy"]["indexes"]:
        report.warn(f"legacy index detected at {legacy}")
    if not index_path.is_file():
        report.warn(".agent-smith/index.json is missing")
        return
    data, error = read_json(index_path)
    if error or not isinstance(data, dict):
        report.error(f".agent-smith/index.json: invalid JSON ({error or 'root is not an object'})")
        return
    if data.get("schemaVersion") != "2.0":
        report.error(".agent-smith/index.json: schemaVersion must be 2.0")
    if data.get("topology") != inspection["topology"]:
        report.error(".agent-smith/index.json: topology differs from repository detection")
    targets = data.get("targets")
    if not isinstance(targets, list) or any(t not in HARNESSES for t in targets):
        report.error(".agent-smith/index.json: targets must contain known harnesses")
    elif inspection["topology"] in {"plugin", "marketplace"} and set(targets) != set(
        inspection["detectedTargets"]
    ):
        report.error(".agent-smith/index.json: targets differ from native manifests")
    component_ids: set[str] = set()
    for component in data.get("components", []):
        if not isinstance(component, dict):
            report.error(".agent-smith/index.json: component entries must be objects")
            continue
        path = component.get("canonicalPath")
        component_id = component.get("id")
        if not component_id:
            report.error(".agent-smith/index.json: component is missing id")
        elif component_id in component_ids:
            report.error(f".agent-smith/index.json: duplicate component id: {component_id}")
        else:
            component_ids.add(component_id)
        if path and not (root / path).exists():
            report.error(f"index component path does not exist: {path}")
    coverage: set[tuple[str, str]] = set()
    for adapter in data.get("adapters", []):
        if not isinstance(adapter, dict):
            report.error(".agent-smith/index.json: adapter entries must be objects")
            continue
        status = adapter.get("status")
        component_id = adapter.get("componentId")
        harness = adapter.get("harness")
        if component_id not in component_ids:
            report.error(f"index adapter references unknown component: {component_id}")
        if harness not in HARNESSES:
            report.error(f"index adapter references unknown harness: {harness}")
        if component_id and harness:
            coverage.add((str(component_id), str(harness)))
        if status not in {"shared", "native", "symlink", "copied"}:
            report.error(f"index adapter has invalid status: {status}")
        path = adapter.get("path")
        source = adapter.get("sourcePath")
        if path and not (root / path).exists() and not (root / path).is_symlink():
            report.error(f"index adapter path does not exist: {path}")
        if status == "copied" and path and source:
            copy_path, source_path = root / path, root / source
            if copy_path.is_dir() and source_path.is_dir():
                actual_hash = directory_hash(source_path)
                if directory_hash(copy_path) != actual_hash:
                    report.error(f"copied adapter has drifted: {path}")
                stored_hash = adapter.get("sourceHash")
                if stored_hash and stored_hash != actual_hash:
                    report.error(f"copied adapter source hash is stale: {path}")
    for gap in data.get("gaps", []):
        if not isinstance(gap, dict):
            report.error(".agent-smith/index.json: gap entries must be objects")
            continue
        status = gap.get("status")
        label = f"{gap.get('componentId', '?')} on {gap.get('harness', '?')}"
        component_id = gap.get("componentId")
        harness = gap.get("harness")
        if component_id not in component_ids:
            report.error(f"compatibility gap references unknown component: {component_id}")
        if harness not in HARNESSES:
            report.error(f"compatibility gap references unknown harness: {harness}")
        if component_id and harness:
            coverage.add((str(component_id), str(harness)))
        if status == "unacknowledged":
            report.error(f"unacknowledged compatibility gap: {label}")
        elif status == "accepted":
            report.warn(f"accepted compatibility gap: {label}")
        elif status != "resolved":
            report.error(f"compatibility gap has invalid status: {label}")
    if isinstance(targets, list):
        for component_id in sorted(component_ids):
            for harness in targets:
                if (component_id, harness) not in coverage:
                    report.error(f"missing adapter or gap: {component_id} on {harness}")
    report.success("validated Agent Smith index v2")


def validate_repository(target: Path) -> tuple[dict[str, Any], Report]:
    inspection = inspect_repository(target)
    root = Path(inspection["root"])
    report = Report()
    for invalid in inspection["invalidManifests"]:
        report.error(f"{invalid['path']}: invalid JSON ({invalid['error']})")
    validate_manifests(root, inspection, report)
    if inspection["topology"] == "marketplace":
        validate_marketplace_plugins(root, inspection, report)
    roots = skill_roots(root, inspection)
    validate_symlink_boundaries(root, roots, report)
    validate_skills(root, inspection, report)
    if inspection["topology"] == "project":
        validate_project_adapters(root, inspection, report)
    validate_index(root, inspection, report)
    return inspection, report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", nargs="?", default=".")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON")
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures")
    args = parser.parse_args()
    inspection, report = validate_repository(Path(args.target))
    payload = {"inspection": inspection, **report.as_dict()}
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print("Agent Smith Validator")
        print(f"Target: {inspection['root']}")
        print(f"Topology: {inspection['topology']}")
        print(f"Targets: {', '.join(inspection['detectedTargets']) or 'not detected'}")
        for message in report.ok:
            print(f"  OK:    {message}")
        for message in report.warnings:
            print(f"  WARN:  {message}")
        for message in report.errors:
            print(f"  ERROR: {message}", file=sys.stderr)
        print(f"Errors: {len(report.errors)}; Warnings: {len(report.warnings)}")
    return 1 if report.errors or (args.strict and report.warnings) else 0


if __name__ == "__main__":
    raise SystemExit(main())
