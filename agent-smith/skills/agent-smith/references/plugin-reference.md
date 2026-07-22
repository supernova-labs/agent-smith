# Multi-harness Plugins and Marketplaces

Use this reference when creating or changing distributable plugins and catalogs. Keep skills shared and distribution metadata native.

## Shared plugin structure

```text
my-plugin/
├── .agent-smith/index.json
├── .claude-plugin/plugin.json
├── .codex-plugin/plugin.json
├── .cursor-plugin/plugin.json
├── skills/
│   └── my-skill/SKILL.md
├── agents/                 # Claude/Cursor when supported
├── hooks/
│   ├── hooks.json          # Share only where schemas match
│   └── hooks-cursor.json   # Cursor adapter when needed
├── scripts/
└── .mcp.json
```

All selected plugin manifests refer to the same real `skills/` directory. Do not copy skills between harness-specific directories.

## Identity contract

Keep these values aligned across manifests:

- Stable kebab-case `name`
- Semantic `version`
- Product description
- Author or developer identity
- Repository and license

Fields unique to a marketplace UI, connector system, or native component schema remain in that harness's manifest.

Before release, fail validation when selected plugin manifests disagree on name or version.

## Claude Code manifest

Location: `.claude-plugin/plugin.json`

Minimal form:

```json
{
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "Reusable agent workflows",
  "author": { "name": "Example Team" }
}
```

Claude discovers conventional root component directories. Use native manifest component fields only when custom paths or additional metadata are required.

Claude plugin dependencies and cross-marketplace permissions are Claude-specific adapters. Preserve version constraints and trust settings; do not copy them into unrelated native manifests.

## Codex manifest

Location: `.codex-plugin/plugin.json`

Minimal skill plugin:

```json
{
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "Reusable agent workflows",
  "skills": "./skills/"
}
```

Paths are relative to the plugin root and begin with `./`. Codex plugins may point to skills, hooks, MCP servers, apps, and presentation metadata.

The default hook location is `hooks/hooks.json`. A manifest hook field overrides that default. Plugin hooks require user trust and use Codex-native plugin environment variables.

## Cursor manifest

Location: `.cursor-plugin/plugin.json`

Use Cursor's current manifest schema to declare shared skills and any native subagents, hooks, rules, or MCP servers. Keep Cursor-only marketplace presentation fields in this manifest.

Do not rely on Cursor's compatibility discovery of `.claude` or `.codex` plugin metadata when a native Cursor manifest is selected.

## Component policy

| Component | Policy |
|---|---|
| Skills | Always share one `skills/` tree |
| Agents | Share Markdown only after checking native schema; Codex plugin agent packaging is a gap |
| Hooks | Share only after matching events, inputs, outputs, trust, and variables |
| Scripts | Share portable executables; use adapter wrappers for environment differences |
| MCP | Share `.mcp.json` only when each selected schema accepts it unchanged |
| Rules/settings | Keep native unless an official common format exists |

## Marketplace locations

| Harness | Repository marketplace manifest |
|---|---|
| Claude Code | `.claude-plugin/marketplace.json` |
| Codex | `.agents/plugins/marketplace.json` |
| Cursor | `.cursor-plugin/marketplace.json` |

Each catalog has its own source schema. Normalize catalog entries internally, but write them back only in their native shape.

For one local plugin stored at `plugins/my-plugin`, use these native forms:

| Harness | Local source |
|---|---|
| Claude Code | `"source": "./plugins/my-plugin"` |
| Codex | `"source": { "source": "local", "path": "./plugins/my-plugin" }` plus installation/authentication policy and category |
| Cursor | `"source": "plugins/my-plugin"` |

Cursor marketplace sources use bare repository-relative directory names. Keep each installable plugin in its own subdirectory rather than pointing a Cursor catalog at the marketplace root. This also gives all three catalogs one unambiguous plugin boundary.

## Marketplace reconciliation

For each catalog entry, derive:

```json
{
  "name": "plugin-a",
  "harness": "codex",
  "sourceType": "local",
  "path": "plugins/plugin-a",
  "managed": true
}
```

Use normalized local path as the logical join key. Do not assume names or array positions are identical.

Rules:

- Local relative source: inspect and manage within repository scope.
- External source: record but do not fetch or mutate.
- Same name, different local path: blocking conflict.
- Same local path, missing native manifest: portability gap or requested adapter work.
- Invalid catalog: validate and report independently; do not let a valid sibling catalog hide it.

## Claude dependency adapters

When maintaining Claude plugin dependencies:

- Prefer semver ranges for dependencies that can break.
- Require the root marketplace to allow cross-marketplace dependencies explicitly.
- Preserve the `{plugin-name}--v{version}` release tag convention where that marketplace uses version resolution.
- Surface unsatisfied, conflicting, or untrusted dependencies during audit.

Do not invent equivalent dependency fields for Codex or Cursor unless their native schemas define them.

## Release checklist

1. All manifests parse and agree on identity and version.
2. Each selected manifest resolves the same `skills/` directory.
3. Every bundled reference stays within the plugin root.
4. Native agents, hooks, and MCP adapters validate.
5. Unsupported components have accepted gaps.
6. Marketplace entries resolve to the intended plugin directory.
7. Structural tests pass.
8. Each available harness loads and invokes a representative skill.
9. Unavailable runtimes are recorded as `not run`.
