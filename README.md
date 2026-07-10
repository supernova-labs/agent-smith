# Agent Smith

A Claude Code plugin that acts as an architect for skill layers. It helps you create, review, audit, and manage skills, agents, hooks, scripts, and plugin infrastructure with quality and coherence.

## Installation

```bash
# Add the marketplace containing Agent Smith
claude marketplace add <marketplace-url>

# Install the plugin
claude plugin install agent-smith

# Or install directly for development
claude plugin install ./path/to/agent-smith
```

## Usage

Invoke with `/agent-smith` followed by what you want to do:

```
/agent-smith create a code review skill focused on security
/agent-smith audit my skills
/agent-smith review the deploy skill, it triggers too often
/agent-smith set up a new plugin for our team
/agent-smith migrate from commands to skills
/agent-smith validate
/agent-smith rebuild the index
```

## Modes

Agent Smith detects the repository context and adapts:

- **Project Mode** — operates in `.claude/skills/` for working projects
- **Plugin Mode** — manages full plugin structure (skills, agents, hooks, manifests)
- **Marketplace Mode** — manages multiple plugins within a marketplace

## What it generates

- Skills (SKILL.md + supporting files)
- Agents (.md files)
- Hooks (hooks.json configurations)
- Scripts (shell scripts for automation)
- Plugin manifests (plugin.json)
- Marketplace manifests (marketplace.json)
- Component index (agent-smith-index.json)

## Development

```bash
# Load the plugin locally
claude --plugin-dir .

# Run validation
bash skills/agent-smith/scripts/validate.sh

# Test in a project
cd /path/to/project && claude --plugin-dir /path/to/agent-smith
```

## License

MIT
