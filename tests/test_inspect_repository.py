from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT_DIR = Path(__file__).parents[1] / "agent-smith/skills/agent-smith/scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from inspect_repository import inspect_repository  # noqa: E402


def write_json(path: Path, data: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")


class InspectRepositoryTests(unittest.TestCase):
    def test_empty_directory_requires_topology_and_targets(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            result = inspect_repository(Path(temp))
        self.assertEqual(result["topology"], "project")
        self.assertTrue(result["isNew"])
        self.assertTrue(result["requiresInput"])
        self.assertEqual(result["detectedTargets"], [])

    def test_claude_legacy_project_is_detected(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".claude/skills/example").mkdir(parents=True)
            result = inspect_repository(root)
        self.assertEqual(result["topology"], "project")
        self.assertEqual(result["detectedTargets"], ["claude"])
        self.assertEqual(result["legacy"]["skillRoots"], [".claude/skills"])

    def test_existing_repository_without_agent_layer_is_not_new_but_requires_input(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "README.md").write_text("# Existing project\n", encoding="utf-8")
            result = inspect_repository(root)
        self.assertFalse(result["isNew"])
        self.assertTrue(result["requiresInput"])
        self.assertIn("no harness target evidence", result["ambiguities"][0])

    def test_neutral_skill_root_is_ambiguous(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".agents/skills/example").mkdir(parents=True)
            result = inspect_repository(root)
        self.assertEqual(result["detectedTargets"], [])
        self.assertEqual(result["ambiguousTargets"], ["codex", "cursor"])
        self.assertTrue(result["requiresInput"])

    def test_three_plugin_manifests_share_plugin_topology(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            for relative in (
                ".claude-plugin/plugin.json",
                ".codex-plugin/plugin.json",
                ".cursor-plugin/plugin.json",
            ):
                write_json(root / relative, {"name": "demo", "version": "1.0.0"})
            result = inspect_repository(root)
        self.assertEqual(result["topology"], "plugin")
        self.assertEqual(result["detectedTargets"], ["claude", "codex", "cursor"])

    def test_marketplaces_join_plugins_by_repository_relative_path(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "plugins/demo").mkdir(parents=True)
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
            result = inspect_repository(root)
        self.assertEqual(result["topology"], "marketplace")
        self.assertEqual(result["conflicts"], [])
        self.assertEqual({p["path"] for p in result["marketplacePlugins"]}, {"plugins/demo"})

    def test_cursor_bare_marketplace_source_is_local(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "demo").mkdir()
            write_json(
                root / ".cursor-plugin/marketplace.json",
                {"name": "demo", "plugins": [{"name": "demo", "source": "demo"}]},
            )
            result = inspect_repository(root)
        self.assertEqual(result["marketplacePlugins"][0]["path"], "demo")
        self.assertTrue(result["marketplacePlugins"][0]["managed"])

    def test_marketplace_same_name_different_paths_is_conflict(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "plugins/a").mkdir(parents=True)
            (root / "plugins/b").mkdir(parents=True)
            write_json(
                root / ".claude-plugin/marketplace.json",
                {"name": "demo", "plugins": [{"name": "demo", "source": "./plugins/a"}]},
            )
            write_json(
                root / ".cursor-plugin/marketplace.json",
                {"name": "demo", "plugins": [{"name": "demo", "source": "./plugins/b"}]},
            )
            result = inspect_repository(root)
        self.assertEqual(len(result["conflicts"]), 1)
        self.assertTrue(result["requiresInput"])


if __name__ == "__main__":
    unittest.main()
