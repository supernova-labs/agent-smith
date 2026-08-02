# Changelog

All notable changes to the Agent Smith plugin will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-08-01

### Added

- "Write for capable models" design principles: intent over rules, calm triggering, brief principles over enumerations, rich references over prose specs, and no show-your-reasoning instructions, following current frontier-model context-engineering guidance.
- Over-prescription is now an explicit review criterion in the Review flow.

### Changed

- Rewrote `SKILL.md` flows as intent plus invariants instead of numbered checklists, consolidated the repeated index/validation closing steps, and compressed the topology "when to ask" cases into one principle.
- Deduplicated guidance across `SKILL.md`, `principles.md`, and `format-reference.md` so each rule lives in exactly one file; `format-reference.md` owns skill format mechanics.
- Skill template now prompts for workflow intent and key decisions rather than numbered steps.

## [1.0.1] - 2026-07-22

### Fixed

- Added native marketplace catalogs for Claude Code, Codex, and Cursor so `supernova-labs/agent-smith` can be added directly as a marketplace source.
- Moved the installable plugin into `agent-smith/`, giving every catalog one shared local source while preserving a single canonical skill tree.
- Added Cursor bare-path marketplace normalization and a regression test for cross-catalog source matching.

### Changed

- Bumped all native plugin manifests to `1.0.1` and updated installation and validation instructions for the marketplace layout.

## [1.0.0] - 2026-07-22

### Added

- Native Claude Code, Codex, and Cursor plugin manifests backed by one shared Agent Smith skill.
- Deterministic repository inspection for project, plugin, marketplace, and multi-marketplace layouts.
- `.agents/skills` project canonical source with per-skill Claude symlinks and hash-protected copy fallback.
- Harness capability reference and native templates for Claude, Codex, and Cursor agents and hooks.
- `.agent-smith/index.json` schema 2.0 with targets, canonical components, adapters, gaps, and normalized marketplaces.
- Python validation for manifest identity, portable skills, symlink boundaries, copy drift, index coverage, and marketplace conflicts.
- Safe index v1 migration preview and write helper.

### Changed

- Reworked the main skill to remove Claude-only tools, variables, models, and invocation assumptions.
- Moved detailed topology, format, and adapter knowledge into on-demand references.
- Replaced the Claude-only validator with a self-contained entrypoint under the packaged skill's `scripts/validate.sh`.
- Updated documentation and examples around behavior-based parity rather than duplicated files.

### Breaking

- Project skills now use `.agents/skills` as their canonical location.
- The index moves to `.agent-smith/index.json` and uses schema version 2.0.
- Shared skill frontmatter is limited to portable Agent Skills fields; harness-only behavior uses adapters.

## [0.2.2] - 2026-07-10

### Fixed

- `validate.sh` died on the first warning: `set -e` aborts on `((WARNINGS++))`, which evaluates to 0 (falsy) when the counter starts at 0. Counters now use `VAR=$((VAR+1))`.
- Error/warning counters were incremented inside pipeline subshells (`find | while read`), so the final Summary always reported 0/0 and the script could never exit non-zero on real errors. Loops now use process substitution / temp files so counts propagate to the main shell.

## [0.2.1] - 2026-07-10

### Fixed

- Skill is now fully self-contained under `skills/agent-smith/`: reference docs moved to `references/` (`principles.md`, `format-reference.md`, `plugin-reference.md`, `index-schema.md`, `templates/`) and `validate.sh` moved from the repo-root `scripts/` into `skills/agent-smith/scripts/`. Previously, marketplaces that repackaged the skill (e.g. snl-skills-marketplace re-homing docs under `references/`) shipped a SKILL.md pointing at flat paths that no longer existed, and `validate.sh` — referenced as `${CLAUDE_SKILL_DIR}/../../scripts/validate.sh` — was never packaged at all. All `${CLAUDE_SKILL_DIR}` references updated; the skill directory can now be copied verbatim anywhere without breaking.

## [0.2.0] - 2026-05-03

### Added

- Plugin Dependencies awareness in `plugin-reference.md`: `dependencies` field schema (bare string vs object with `name`/`version`/`marketplace`), semver range examples, cross-marketplace deps with `allowCrossMarketplaceDependenciesOn`, the `{plugin-name}--v{version}` tagging convention and `claude plugin tag`, `claude plugin prune` for orphaned auto-installed deps, and the full error reference (`dependency-unsatisfied`, `dependency-version-unsatisfied`, `range-conflict`, `no-matching-tag`, `cross-marketplace`).
- Create flow now suggests declaring a plugin dependency when a new component clearly reuses functionality from another installable plugin.
- Setup flow prompts for `dependencies` during plugin setup and for `allowCrossMarketplaceDependenciesOn` during marketplace setup.
- Audit flow gains a "Plugin Dependencies" check (unpinned bare-string deps, missing cross-marketplace allowlist, undeclared implicit deps, missing release tags).

## [0.1.0] - 2026-04-07

### Added

- Initial release of the Agent Smith plugin
- Core `/agent-smith` slash command with natural language intent classification
- Three operating modes: Project, Plugin, and Marketplace
- Create flow for skills, agents, hooks, and scripts with built-in templates
- Review flow for evaluating components against architecture principles
- Audit flow for analyzing the full skill graph (redundancy, gaps, granularity)
- Setup flow for bootstrapping new plugins and marketplaces from scratch
- Migrate flow for converting legacy `commands/` to modern `skills/` format
- Validate flow with `scripts/validate.sh` (frontmatter, line count, naming, manifests, index)
- Index management via `agent-smith-index.json` (component graph, relationships, rebuild)
- Supporting reference files: principles, format spec, plugin reference, index schema
- Starter templates for skills, agents, hooks, and scripts
- Marketplace mode: validates each plugin individually
- Language-aware: responds in the user's language
