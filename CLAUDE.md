# Agent Smith — Development Guide

This is the development repo for the Agent Smith plugin. The plugin provides a single `/agent-smith` slash command that acts as an architect for Claude Code skill layers.

## What gets distributed

Only the plugin contents: `.claude-plugin/`, `skills/`, `scripts/`, and `LICENSE`. The `CLAUDE.md` and `README.md` are for development only.

## Key constraints

- `skills/agent-smith/SKILL.md` must stay under 500 lines. Delegate detail to supporting files.
- Supporting files are loaded on-demand via `${CLAUDE_SKILL_DIR}/filename.md` references.
- The plugin must work in three contexts: Project mode (.claude/), Plugin mode (.claude-plugin/plugin.json), and Marketplace mode (.claude-plugin/marketplace.json).

## File structure

- `skills/agent-smith/SKILL.md` — the main skill (the brain)
- `skills/agent-smith/references/principles.md` — architecture principles for skill design
- `skills/agent-smith/references/format-reference.md` — Agent Skills format spec
- `skills/agent-smith/references/plugin-reference.md` — plugin & marketplace structure
- `skills/agent-smith/references/index-schema.md` — schema for agent-smith-index.json
- `skills/agent-smith/references/templates/` — starter templates for skills, agents, hooks, scripts
- `skills/agent-smith/scripts/validate.sh` — artifact validation script

## Testing

1. `bash skills/agent-smith/scripts/validate.sh` — runs structural validation on the plugin itself
2. `claude --plugin-dir .` — loads the plugin locally for manual testing
3. Test in a project repo: `/agent-smith create a code review skill`
4. Test in por-marketplace: `/agent-smith audit`

## Versioning & Releases

- Version lives in `.claude-plugin/plugin.json` → `version` field (semver)
- Bump the version whenever publishing a release — this is how Claude Code detects updates
- **Official Anthropic marketplaces**: auto-update enabled by default
- **Third-party marketplaces**: auto-update disabled by default; users run `claude plugin update agent-smith` or enable auto-update via `/plugin` UI
- Marketplace entries can pin to a `ref` (tag/branch) or `sha` (exact commit) for stability
- Update `CHANGELOG.md` with every version bump

## Reference

The `por-marketplace` repo at `/Users/luisnovo/dev/projetos/por-marketplace` is a real-world plugin used as a design reference.
