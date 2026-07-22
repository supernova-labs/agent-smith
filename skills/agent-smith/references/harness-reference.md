# Harness Capability Reference

Use this reference when translating logical components into Claude Code, Codex, and Cursor adapters. Product formats change; validate generated artifacts with the installed harness when possible.

## Capability matrix

| Capability | Claude Code | Codex | Cursor |
|---|---|---|---|
| Project skills | `.claude/skills` | `.agents/skills` | `.agents/skills` or `.cursor/skills` |
| Plugin skills | Root `skills/` | Root `skills/` | Root `skills/` |
| Plugin manifest | `.claude-plugin/plugin.json` | `.codex-plugin/plugin.json` | `.cursor-plugin/plugin.json` |
| Marketplace manifest | `.claude-plugin/marketplace.json` | `.agents/plugins/marketplace.json` | `.cursor-plugin/marketplace.json` |
| Project agents | `.claude/agents/*.md` | `.codex/agents/*.toml` | `.cursor/agents/*.md` |
| Plugin agents | Root `agents/*.md` | No published plugin adapter; record a gap | Root `agents/` |
| Hooks | Settings or plugin hooks | Codex hooks or plugin hooks | Cursor hooks or plugin hooks |
| MCP | Settings or `.mcp.json` | Config or plugin `.mcp.json` | `.cursor/mcp.json` or plugin MCP |

The table describes discovery locations, not semantic equivalence.

## Claude Code

Project skills normally live under `.claude/skills`. For multi-harness projects, place the canonical directory under `.agents/skills` and expose each skill with a relative symlink.

Claude agents use Markdown frontmatter and instructions. Plugin agents live at the plugin root. Project hooks belong in `.claude/settings.json`; plugin hooks normally use `hooks/hooks.json`.

Claude-specific skill fields may include invocation hints, model, isolation, agent, and hooks. Do not require these fields in a shared skill unless the other targets safely preserve the intended behavior.

## Codex

Codex discovers project skills under `.agents/skills`. Custom project agents use standalone TOML files under `.codex/agents` with required `name`, `description`, and `developer_instructions` fields.

Codex plugins require `.codex-plugin/plugin.json` and can bundle `skills/`, `hooks/`, `.mcp.json`, apps, and assets. Published plugin structure does not currently provide a native bundled custom-agent directory; represent that case as a gap rather than shipping an unused file.

Codex plugin hook commands receive `PLUGIN_ROOT` and `PLUGIN_DATA`. Compatibility variables may exist, but new adapters should use native names.

## Cursor

Cursor discovers the shared `.agents/skills` project location and its native `.cursor/skills` location. Prefer `.agents/skills` so Codex and Cursor consume the same content without adapters.

Cursor plugins can bundle skills, subagents, hooks, rules, and MCP configuration. Use Cursor-native schemas for those components and point the plugin manifest at root resources as required.

Cursor may discover compatible Claude or Codex directories. Do not create duplicate Cursor-specific skills merely because compatibility discovery exists; current Cursor versions deduplicate common cross-harness locations, but one canonical location remains safer.

## Agent translation

Translate these concepts explicitly:

| Logical concept | Claude/Cursor Markdown | Codex TOML |
|---|---|---|
| Identifier | `name` | `name` |
| Selection hint | `description` | `description` |
| Instructions | Markdown body | `developer_instructions` |
| Model | Native frontmatter field | `model` |
| Reasoning | Native effort field when supported | `model_reasoning_effort` |
| Tool boundary | Native tools/permissions | Sandbox and config fields |

If a field lacks a truthful mapping, omit it only after recording a gap.

## Hook translation

Hook event names, matchers, input JSON, blocking behavior, trust prompts, environment variables, and response shapes may differ.

Share a hook file only after checking all of those properties. Otherwise keep harness-specific files, for example:

```text
hooks/
├── hooks.json
└── hooks-cursor.json
```

Record both files as adapters of the same logical hook component.

## Verification

For each target:

1. Validate the native schema.
2. Confirm discovery from the intended scope.
3. Invoke a representative workflow.
4. Confirm referenced scripts and files resolve after installation.
5. Report an unavailable CLI or missing authentication as `not run`.
