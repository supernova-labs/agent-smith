# Agent Smith — Development Guide

This repository distributes the same Agent Smith skill to Claude Code, Codex, and Cursor.

## Invariants

- `skills/agent-smith/` is the single canonical skill source.
- `.claude-plugin`, `.codex-plugin`, and `.cursor-plugin` are native distribution adapters.
- All plugin manifests must agree on `name` and `version`.
- `skills/agent-smith/SKILL.md` must use portable frontmatter and stay below 500 lines.
- Harness-specific formats belong in references, templates, or manifests rather than the shared workflow.
- `.agent-smith/index.json` uses schema 2.0 and must cover every component/target pair.
- Validation must report unavailable runtime smoke tests as `not run`, not passed.

## Important paths

- `skills/agent-smith/SKILL.md` — portable workflow
- `skills/agent-smith/references/principles.md` — architecture principles
- `skills/agent-smith/references/format-reference.md` — portable Agent Skills format
- `skills/agent-smith/references/harness-reference.md` — native capability and adapter matrix
- `skills/agent-smith/references/repository-topologies.md` — detection, symlinks, and migration
- `skills/agent-smith/references/plugin-reference.md` — plugins and marketplaces
- `skills/agent-smith/references/index-schema.md` — index schema 2.0
- `skills/agent-smith/scripts/` — deterministic inspection, migration, and validation
- `skills/agent-smith/references/templates/` — portable and harness-specific templates
- `tests/` — isolated repository fixtures and regression tests

## Validation

```bash
bash skills/agent-smith/scripts/validate.sh
python3 -m unittest discover -s tests -v
```

For runtime verification, load or install the repository separately in Claude Code, Codex, and Cursor. Authentication-dependent checks are release requirements but must remain distinct from structural validation.

## Releases

- Keep all three plugin manifest versions synchronized.
- Update `CHANGELOG.md` for every release.
- Validate the repository before tagging.
- Record structural and runtime results for all targets.
