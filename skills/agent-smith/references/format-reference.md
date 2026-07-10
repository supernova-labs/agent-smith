# Claude Code File Format Reference

Technical specification for all Claude Code skill layer file formats.

---

## SKILL.md Frontmatter

The YAML frontmatter block at the top of SKILL.md defines metadata and behavior. All fields are optional except that a skill must have a SKILL.md file.

```yaml
---
# Display name (defaults to directory name if omitted)
name: review-pr

# Drives auto-trigger matching. Front-load verbs and key use case.
# Max 250 chars recommended.
description: >
  Review pull request changes for bugs, style issues, and missing test coverage.
  Triggered when user asks to review a PR or check code quality.

# Hint shown to user about what arguments the skill accepts
argument-hint: "[PR number or branch name]"

# If true, Claude will never auto-invoke this skill — only manual /slash invocation
disable-model-invocation: false

# If false, the skill is hidden from the user's slash command list.
# Useful for sub-skills that are only called by other skills or agents.
user-invocable: true

# Restrict which tools the skill can use. Principle of least privilege.
allowed-tools:
  - Read
  - Grep
  - Glob
  - Bash

# Override the default model for this skill
model: claude-sonnet-4-20250514

# Override thinking effort: low, medium, high
effort: high

# Execution context:
#   "fork" — runs in an isolated sub-conversation, returns summary
#   (omit or leave empty for default inline execution)
context: fork

# Delegate execution to a named agent
agent: code-reviewer

# Lifecycle hooks (run shell commands at specific points)
hooks:
  pre: "echo 'Starting review...'"
  post: "echo 'Review complete.'"

# Restrict skill to only activate when working in these paths
paths:
  - "src/**"
  - "lib/**"

# Override the shell used for Bash tool calls within this skill
shell: /bin/bash
---
```

---

## SKILL.md Body

The body is Markdown containing instructions that Claude follows when the skill is invoked. It supports several variable substitutions:

| Variable | Description |
|---|---|
| `$ARGUMENTS` | The full argument string passed after the slash command |
| `$0` | The skill name |
| `$1`, `$2`, `$N` | Positional arguments (space-separated) |
| `${CLAUDE_SKILL_DIR}` | Absolute path to the directory containing this SKILL.md |
| `${CLAUDE_SESSION_ID}` | Unique ID for the current Claude Code session |

Example body:

```markdown
You are a code reviewer. Analyze the PR specified by $ARGUMENTS.

1. Read ${CLAUDE_SKILL_DIR}/review-checklist.md for the review criteria.
2. Use `gh pr diff $1` to get the changes.
3. Review each file against the checklist.
4. Output findings in a structured format.
```

---

## Dynamic Context Injection

Inline dynamic context runs a shell command and injects its stdout into the prompt before Claude sees the skill instructions.

**Inline syntax** (single command):

```markdown
Current git branch: !`git branch --show-current`
```

**Block syntax** (multi-line script):

````markdown
```!
git log --oneline -10
```
````

The output replaces the command block in the rendered instructions. This runs at skill load time, not during execution. Use it for injecting dynamic state like current branch, file listings, or environment info.

---

## Agent Format

Agents are `.md` files in the `agents/` directory (`.claude/agents/` for project mode, `agents/` for plugins).

```yaml
---
# Required: display name
name: code-reviewer

# Description for agent selection
description: Reviews code for quality, security, and style issues

# Override model
model: claude-sonnet-4-20250514

# Override effort
effort: high

# Maximum tool-use turns before the agent stops
maxTurns: 15

# Allowed tools (allowlist)
tools:
  - Read
  - Grep
  - Glob
  - Bash

# Disallowed tools (blocklist — mutually exclusive with tools)
disallowedTools:
  - Write
  - Edit

# Skills this agent can invoke
skills:
  - lint-check
  - test-runner

# Persistent memory notes for the agent
memory: >
  Always check for type safety issues in TypeScript files.
  Prefer suggesting fixes over just reporting problems.
---

Agent instructions go here in the body, same as SKILL.md.
The agent will follow these instructions when delegated to.
```

---

## Hook Format

Hooks are defined in JSON configuration. For plugins, this is `hooks/hooks.json`. For project mode, hooks are in `.claude/settings.json` under the `hooks` key.

**Available events**:

| Event | When it fires |
|---|---|
| `SessionStart` | When a Claude Code session begins |
| `UserPromptSubmit` | Before the user's message is sent to Claude |
| `PreToolUse` | Before a tool call is executed |
| `PostToolUse` | After a tool call completes |
| `Stop` | When Claude finishes a response |
| `SubagentStart` | When a sub-agent begins execution |
| `SubagentStop` | When a sub-agent finishes |

**Hook types**: `command` (shell), `http` (webhook), `prompt` (inject text), `agent` (delegate)

**Example hooks.json**:

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write",
        "type": "command",
        "command": "echo 'About to write a file...'"
      }
    ],
    "Stop": [
      {
        "type": "command",
        "command": "${CLAUDE_PLUGIN_ROOT}/scripts/on-stop.sh"
      }
    ]
  }
}
```

The `matcher` field filters which tool triggers the hook. Omit it to match all invocations of that event.

---

## Script Conventions

- Shell scripts go in `scripts/` (general purpose) or `bin/` (CLI tools)
- Scripts in `bin/` are automatically added to PATH during plugin execution
- Use `${CLAUDE_PLUGIN_ROOT}` for plugin-relative paths in scripts
- Scripts should be executable (`chmod +x`)
- Prefer `#!/usr/bin/env bash` shebang for portability

---

## Directory Conventions

### Project Mode

```
.claude/
  skills/
    <skill-name>/
      SKILL.md
      supporting-file.md
  agents/
    <agent-name>.md
  settings.json          # hooks, permissions, etc.
```

### Plugin Mode

```
.claude-plugin/
  plugin.json
skills/
  <skill-name>/
    SKILL.md
    supporting-file.md
agents/
  <agent-name>.md
hooks/
  hooks.json
scripts/
  helper.sh
bin/
  cli-tool
```

---

## Supporting Files

Supporting files are placed alongside SKILL.md in the same directory. They are referenced via `Read ${CLAUDE_SKILL_DIR}/filename` and loaded on-demand during skill execution.

They are NOT preloaded. The skill only pays the context cost when it explicitly reads them. This is the primary mechanism for keeping SKILL.md under 500 lines while still having access to extensive domain knowledge, templates, and reference material.

Common patterns:
- `templates/` subdirectory for file templates
- `*-reference.md` for domain knowledge
- `schema.json` for validation schemas
- `examples/` subdirectory for example files
