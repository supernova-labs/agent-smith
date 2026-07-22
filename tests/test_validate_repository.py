from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).parents[1] / "agent-smith/skills/agent-smith/scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from migrate_index import migrate_index_data  # noqa: E402
from inspect_repository import inspect_repository  # noqa: E402
from validate_repository import validate_repository  # noqa: E402


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


def write_skill(root: Path, name: str = "demo", body: str = "Perform the demo task.\n") -> Path:
    skill = root / name
    skill.mkdir(parents=True, exist_ok=True)
    (skill / "SKILL.md").write_text(
        f"---\nname: {name}\ndescription: Run the demo workflow when testing repositories.\n---\n\n{body}",
        encoding="utf-8",
    )
    return skill


def base_index(topology: str, targets: list[str], canonical: str) -> dict[str, object]:
    return {
        "schemaVersion": "2.0",
        "topology": topology,
        "targets": targets,
        "canonicalPaths": {"skills": canonical, "index": ".agent-smith/index.json"},
        "lastUpdated": "2026-07-22T00:00:00Z",
        "components": [
            {
                "id": "skill:demo",
                "type": "skill",
                "name": "demo",
                "canonicalPath": f"{canonical}/demo/SKILL.md",
            }
        ],
        "adapters": [],
        "gaps": [],
        "marketplaces": [],
    }


class ValidateRepositoryTests(unittest.TestCase):
    def test_valid_project_symlink(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            canonical = write_skill(root / ".agents/skills")
            adapter = root / ".claude/skills/demo"
            adapter.parent.mkdir(parents=True)
            adapter.symlink_to(Path("../../.agents/skills/demo"))
            index = base_index("project", ["claude"], ".agents/skills")
            index["adapters"] = [
                {
                    "componentId": "skill:demo",
                    "harness": "claude",
                    "status": "symlink",
                    "path": ".claude/skills/demo",
                    "sourcePath": ".agents/skills/demo",
                }
            ]
            write_json(root / ".agent-smith/index.json", index)
            _, report = validate_repository(root)
        self.assertEqual(report.errors, [])
        self.assertTrue(canonical.name == "demo")

    def test_symlink_escaping_repository_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp, tempfile.TemporaryDirectory() as outside:
            root = Path(temp)
            external_skill = write_skill(Path(outside) / "skills")
            adapter = root / ".claude/skills/demo"
            adapter.parent.mkdir(parents=True)
            adapter.symlink_to(external_skill)
            _, report = validate_repository(root)
        self.assertTrue(any("escapes repository" in error for error in report.errors))

    def test_copied_adapter_drift_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_skill(root / ".agents/skills", body="Canonical.\n")
            write_skill(root / ".claude/skills", body="Diverged.\n")
            _, report = validate_repository(root)
        self.assertTrue(any("drifted" in error for error in report.errors))

    def test_unacknowledged_gap_and_missing_coverage_are_errors(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
                write_json(root / relative, {"name": "demo", "version": "1.0.0"})
            write_skill(root / "skills")
            index = base_index("plugin", ["claude", "codex"], "skills")
            index["adapters"] = [
                {
                    "componentId": "skill:demo",
                    "harness": "claude",
                    "status": "shared",
                    "path": "skills/demo/SKILL.md",
                }
            ]
            index["gaps"] = [
                {
                    "componentId": "skill:demo",
                    "harness": "codex",
                    "capability": "invocation",
                    "reason": "Not confirmed",
                    "status": "unacknowledged",
                }
            ]
            write_json(root / ".agent-smith/index.json", index)
            _, report = validate_repository(root)
        self.assertTrue(any("unacknowledged" in error for error in report.errors))

    def test_accepted_gap_covers_target_with_warning(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in (".claude-plugin/plugin.json", ".codex-plugin/plugin.json"):
                write_json(root / relative, {"name": "demo", "version": "1.0.0"})
            write_skill(root / "skills")
            index = base_index("plugin", ["claude", "codex"], "skills")
            index["adapters"] = [
                {
                    "componentId": "skill:demo",
                    "harness": "claude",
                    "status": "shared",
                    "path": "skills/demo/SKILL.md",
                }
            ]
            index["gaps"] = [
                {
                    "componentId": "skill:demo",
                    "harness": "codex",
                    "capability": "invocation",
                    "reason": "Accepted for this fixture",
                    "status": "accepted",
                }
            ]
            write_json(root / ".agent-smith/index.json", index)
            _, report = validate_repository(root)
        self.assertEqual(report.errors, [])
        self.assertTrue(any("accepted compatibility gap" in warning for warning in report.warnings))

    def test_v1_index_conversion_preserves_components(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_skill(root / ".claude/skills")
            inspection = inspect_repository(root)
            migrated = migrate_index_data(
                {
                    "version": "1.0",
                    "mode": "project",
                    "components": {
                        "skills": [
                            {
                                "name": "demo",
                                "path": ".claude/skills/demo/SKILL.md",
                                "description": "Demo",
                            }
                        ]
                    },
                },
                inspection,
            )
        self.assertEqual(migrated["schemaVersion"], "2.0")
        self.assertEqual(migrated["components"][0]["id"], "skill:demo")
        self.assertEqual(migrated["targets"], ["claude"])

    def test_missing_markdown_reference_is_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_json(root / ".claude-plugin/plugin.json", {"name": "demo", "version": "1.0.0"})
            write_skill(root / "skills", body="Read [the policy](references/missing.md).\n")
            _, report = validate_repository(root)
        self.assertTrue(any("referenced file does not exist" in error for error in report.errors))

    def test_plugin_manifests_with_different_skill_roots_are_error(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_json(root / ".claude-plugin/plugin.json", {"name": "demo", "version": "1.0.0"})
            write_json(
                root / ".codex-plugin/plugin.json",
                {"name": "demo", "version": "1.0.0", "skills": "./other-skills/"},
            )
            write_skill(root / "skills")
            write_skill(root / "other-skills")
            _, report = validate_repository(root)
        self.assertTrue(any("same skills directory" in error for error in report.errors))

    def test_marketplace_requires_each_native_plugin_manifest(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_json(
                root / ".claude-plugin/marketplace.json",
                {"name": "demo", "plugins": [{"name": "demo", "source": "./plugins/demo"}]},
            )
            write_json(
                root / ".agents/plugins/marketplace.json",
                {
                    "name": "demo",
                    "plugins": [
                        {
                            "name": "demo",
                            "source": {"source": "local", "path": "./plugins/demo"},
                        }
                    ],
                },
            )
            plugin_root = root / "plugins/demo"
            write_json(
                plugin_root / ".claude-plugin/plugin.json",
                {"name": "demo", "version": "1.0.0"},
            )
            write_skill(plugin_root / "skills")
            _, report = validate_repository(root)
        self.assertTrue(
            any("missing manifest required by codex" in error for error in report.errors)
        )

    def test_marketplace_validates_shared_local_plugin(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            plugin_root = root / "plugins/demo"
            write_skill(plugin_root / "skills")
            catalogs = {
                ".claude-plugin/marketplace.json": "./plugins/demo",
                ".cursor-plugin/marketplace.json": "./plugins/demo",
            }
            for relative, source in catalogs.items():
                write_json(
                    root / relative,
                    {"name": "demo", "plugins": [{"name": "demo", "source": source}]},
                )
            for relative in (
                ".claude-plugin/plugin.json",
                ".cursor-plugin/plugin.json",
            ):
                write_json(plugin_root / relative, {"name": "demo", "version": "1.0.0"})
            _, report = validate_repository(root)
        self.assertEqual(report.errors, [])

    def test_codex_marketplace_requires_policy_and_category(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            write_json(
                root / ".agents/plugins/marketplace.json",
                {
                    "name": "demo",
                    "plugins": [
                        {
                            "name": "demo",
                            "source": {"source": "local", "path": "./plugins/demo"},
                        }
                    ],
                },
            )
            _, report = validate_repository(root)
        self.assertTrue(any("Codex policy is required" in error for error in report.errors))
        self.assertTrue(any("Codex category is required" in error for error in report.errors))


if __name__ == "__main__":
    unittest.main()
