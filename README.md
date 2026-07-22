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

Install from a configured Claude marketplace, or load a local checkout while developing:

```bash
claude --plugin-dir /path/to/agent-smith
```

Invoke `/agent-smith` or ask Claude to use Agent Smith for a matching task.

### Codex

Add the repository to a Codex marketplace and install the plugin, or add the checkout to a local repository marketplace at `.agents/plugins/marketplace.json`.

After installation, start a new Codex session and invoke `$agent-smith` or ask Codex to design or maintain a skill layer.

### Cursor

Install the checkout from Cursor's plugin interface or publish the repository through a Cursor marketplace. The native descriptor is `.cursor-plugin/plugin.json`.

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

Agent Smith reads Claude, Codex, and Cursor marketplace manifests independently, joins local plugins by normalized source directory, and never mutates external sources.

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
bash skills/agent-smith/scripts/validate.sh
bash skills/agent-smith/scripts/validate.sh /path/to/repository
```

Machine-readable inspection and validation are also available:

```bash
python3 skills/agent-smith/scripts/inspect_repository.py . --json
python3 skills/agent-smith/scripts/validate_repository.py . --json
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Compatibility contract

Each logical component/target pair is represented as shared, native, symlinked, copied, or an explicit compatibility gap. Unacknowledged gaps and silent drift fail validation; accepted gaps remain visible as warnings.

## License

MIT
