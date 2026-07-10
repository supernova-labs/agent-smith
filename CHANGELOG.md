# Changelog

All notable changes to the Agent Smith plugin will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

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
