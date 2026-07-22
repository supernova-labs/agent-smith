# Agent Smith

Agent Smith architects, creates, reviews, migrates, and validates portable agent capability layers for Claude Code, Codex, and Cursor.

It keeps Agent Skills in one canonical location and surrounds them with native manifests and adapters for each selected harness.

## What it manages

- Agent Skills and supporting resources
- Project-level agents and hooks
- Multi-harness plugin manifests
- Single- and multi-harness marketplaces
- Symlink-based project discovery with copy-and-hash fallback
- `.agent-smith/index.json` component, adapter, and compatibility state
- Migration from Claude-only project layouts and Agent Smith index v1

## Installation

### Claude Code

Add the repository as a marketplace and install Agent Smith:

```bash
claude plugin marketplace add supernova-labs/agent-smith
claude plugin install agent-smith@agent-smith
```

For local development, load the nested plugin package with `claude --plugin-dir /path/to/checkout/agent-smith`. Then invoke `/agent-smith` or ask Claude to use Agent Smith for a matching task.

### Codex

Add the repository as a marketplace and install Agent Smith:

```bash
codex plugin marketplace add supernova-labs/agent-smith
codex plugin add agent-smith@agent-smith
```

After installation, start a new Codex session and invoke `$agent-smith` or ask Codex to design or maintain a skill layer.

### Cursor

Team and Enterprise admins can import `https://github.com/supernova-labs/agent-smith` under **Dashboard → Settings → Plugins → Team Marketplaces**. The catalog exposes the nested Cursor plugin package.

Ask Cursor to use `agent-smith`, or invoke it from the skill menu when available.

## Repository models

### Project

```text
.agent-smith/index.json
.agents/skills/<skill>/SKILL.md
.claude/skills/<skill> -> ../../.agents/skills/<skill>
```

`.agents/skills` is canonical. Codex and Cursor consume it directly; Claude uses one relative symlink per skill. When symlinks are unavailable, Agent Smith creates a hash-protected copy and reports drift.

### Plugin

```text
.claude-plugin/plugin.json
.codex-plugin/plugin.json
.cursor-plugin/plugin.json
skills/<skill>/SKILL.md
```

All manifests consume the same `skills/` tree. Agents, hooks, MCP, rules, and settings use native adapters where their schemas differ.

### Marketplace

This repository is itself a native marketplace for all three harnesses:

```text
.claude-plugin/marketplace.json
.agents/plugins/marketplace.json
.cursor-plugin/marketplace.json
agent-smith/
  .claude-plugin/plugin.json
  .codex-plugin/plugin.json
  .cursor-plugin/plugin.json
  skills/agent-smith/SKILL.md
```

The three catalogs resolve to the same `agent-smith/` package. Within repositories it manages, Agent Smith reads native marketplace manifests independently, joins local plugins by normalized source directory, and never mutates external sources.

## Usage examples

```text
Use agent-smith to create a portable code review skill.
Use agent-smith to add Codex and Cursor support to this Claude plugin.
Use agent-smith to audit this marketplace for cross-harness drift.
Use agent-smith to migrate the project skills to .agents/skills.
Use agent-smith to validate all manifests, adapters, and compatibility gaps.
```

Agent Smith inspects the repository first. It asks for topology and targets in a new repository, asks when detection is ambiguous, and previews structural changes before writing.

## Validation

Validate this checkout or another repository:

```bash
bash agent-smith/skills/agent-smith/scripts/validate.sh
bash agent-smith/skills/agent-smith/scripts/validate.sh /path/to/repository
```

Machine-readable inspection and validation are also available:

```bash
python3 agent-smith/skills/agent-smith/scripts/inspect_repository.py . --json
python3 agent-smith/skills/agent-smith/scripts/validate_repository.py . --json
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Compatibility contract

Each logical component/target pair is represented as shared, native, symlinked, copied, or an explicit compatibility gap. Unacknowledged gaps and silent drift fail validation; accepted gaps remain visible as warnings.

## License

MIT
