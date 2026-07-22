# Repository Topologies and Migration

## Detection order

Resolve the nearest Git root first. Inspect the requested directory itself when no Git root exists.

Classify topology in this order:

1. `marketplace` when any native marketplace manifest exists.
2. `plugin` when any native plugin manifest exists and no marketplace manifest exists.
3. `project` otherwise.

Topology and harness targets are independent. A marketplace can contain Claude, Codex, and Cursor catalogs simultaneously.

## Authoritative signals

| Harness | Strong signals |
|---|---|
| Claude | `.claude-plugin`, `.claude/skills`, `.claude/agents`, `.claude/settings.json` |
| Codex | `.codex-plugin`, `.codex/agents`, `.codex/config.toml` |
| Cursor | `.cursor-plugin`, `.cursor/skills`, `.cursor/agents`, `.cursor/hooks.json`, `.cursor/rules` |

`.agents/skills` proves that an Agent Skills layer exists but cannot distinguish Codex from Cursor. Ask which targets are intended when no stronger signal resolves that ambiguity.

Generic instruction files are not target evidence.

## Project layout

```text
.agent-smith/
  index.json
.agents/
  skills/
    example/
      SKILL.md
.claude/
  skills/
    example -> ../../.agents/skills/example
.codex/
  agents/
.cursor/
  agents/
```

Create only directories required by selected components and targets.

## Plugin layout

```text
.agent-smith/index.json
.claude-plugin/plugin.json
.codex-plugin/plugin.json
.cursor-plugin/plugin.json
skills/
agents/
hooks/
scripts/
.mcp.json
```

Only `skills/` is guaranteed to be shared. Other root resources may be shared when native schemas are actually compatible.

## Marketplace normalization

Read every marketplace manifest independently. For each entry capture:

- Harness
- Plugin name
- Original source value
- Normalized local source path, if any
- Local or external source type
- Whether the repository manages the target

Group local entries by normalized directory path. Array order has no meaning across catalogs.

The same name mapped to different local paths is a blocking conflict. Different native names mapped to the same local path may be intentional but require confirmation before changing identity metadata.

Never traverse or modify remote, Git, npm, or otherwise external sources during a local operation.

## Symlink policy

Create one relative symlink per skill. This keeps individual skills addable and removable and avoids owning an entire harness directory.

Before replacing an existing path:

1. Resolve both paths without following an untrusted external symlink.
2. Ensure the destination stays inside the repository.
3. Compare full directory hashes when both contain data.
4. Stop on divergence.

Reject broken symlinks and symlinks that escape the repository.

## Copy fallback

When the operating system or checkout cannot preserve symlinks:

1. Copy the complete canonical skill directory.
2. Calculate a SHA-256 directory hash using relative filenames and contents.
3. Record a `copied` adapter with `sourcePath` and `sourceHash`.
4. Recalculate both hashes during validation.
5. Fail validation when they differ.

Do not update a divergent copy automatically; show the diff and ask which source is authoritative.

## Claude project migration

For each `.claude/skills/<name>` without a matching canonical skill:

1. Preview `.agents/skills/<name>` and the replacement symlink.
2. Copy the legacy skill to the canonical path.
3. Verify identical hashes.
4. Move the original to a temporary recovery name inside the repository.
5. Create the relative symlink.
6. Validate skill references and harness discovery.
7. Remove the recovery copy only after successful validation and user-authorized cleanup.

If a canonical skill already exists, compare hashes. Equal content can be linked; different content requires a user decision.

## Index migration

Recognize these v1 locations:

- `.claude/agent-smith-index.json`
- `agent-smith-index.json`

Preview conversion with `scripts/migrate_index.py`. Write `.agent-smith/index.json` only after confirmation. Preserve the v1 file through validation; subsequent cleanup is a separate destructive action.

## Recovery rules

- Never overwrite a divergent source.
- Never delete the only verified copy.
- Keep migrations within the repository.
- Report every move, link, copy, and retained recovery path.
- Rebuild the index from the final filesystem state.
