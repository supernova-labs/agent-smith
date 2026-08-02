# Skill Design Principles

Apply these principles when creating, reviewing, or migrating agent capability layers.

## Write for capable models

Current frontier models follow instructions well enough that over-specification degrades output instead of protecting it. Write instructions accordingly:

- **State intent, not rules.** Write an explicit rule only when it prevents a specific, demonstrable failure mode. Otherwise describe the outcome and let the model read the situation. "Write code that reads like the surrounding code" beats a list of formatting prohibitions.
- **Trigger calmly.** Do not use emphasis like "CRITICAL", "You MUST", or "ALWAYS" to force activation. On current models this causes over-triggering; a specific description is sufficient.
- **Prefer a brief principle over an enumeration.** A short statement of when something applies replaces a list of cases, and the list freezes answers the model would decide better in context.
- **Prefer rich references over prose specs.** Scripts, test suites, schemas, and rubrics are verifiable and stay accurate; long markdown descriptions of the same behavior drift.
- **Never instruct the model to reproduce its internal reasoning in the response.** On some models this triggers a refusal category; on all models it adds noise. If visibility matters, ask for evidence-backed conclusions instead.

When reviewing an existing skill, separate instructions that compensate for weaker models (remove them) from domain knowledge and safety invariants the model cannot derive (keep those, however specific they are).

## Portable core, native edges

Keep reusable workflow knowledge in an Agent Skills-compatible `SKILL.md`. Put models, tool names, lifecycle hooks, permissions, subagent formats, and distribution metadata in harness-specific adapters.

A shared file is portable only when every selected harness can interpret its behavior truthfully. Unknown fields being ignored is not evidence of compatibility.

## One canonical source

Each logical skill has exactly one authoritative directory:

- Project: `.agents/skills/<name>`
- Plugin: `skills/<name>`

Use relative symlinks for discovery paths where supported. Use copies only as an explicit, hash-protected fallback.

## Single responsibility

Each skill should express one coherent capability in one sentence. Split unrelated workflows instead of joining them with a broad name.

Good: “Review Python changes for security vulnerabilities.”

Bad: “Review code, generate tests, and deploy the application.”

## Appropriate granularity

A useful skill generally coordinates several meaningful decisions or steps. Avoid both one-command wrappers and monolithic skills that cover unrelated jobs.

Extract detailed knowledge to `references/`, repeated deterministic work to `scripts/`, and reusable output material to `assets/`.

## Trigger quality

The description is the primary discovery contract. It should state:

- What the skill does.
- The concrete situations in which it applies.
- Terms users are likely to use.

Keep the description specific enough to avoid unrelated activation.

## Minimal metadata

Use only the metadata a shared skill needs, preferring the Agent Skills standard fields listed in `format-reference.md`. Put vendor-only metadata in native adapter files.

## Explicit compatibility

For each component and target, record whether support is shared, native, symlinked, copied, or a gap. An accepted gap is better than a misleading adapter.

Compare semantics, not syntax:

- Trigger and invocation behavior
- Available tools and permissions
- Isolation and sandbox behavior
- Lifecycle events
- Referenced files and environment variables
- Installation and discovery scope

## Safe migrations

Migration is a verified transition, not a blind move:

1. Copy or generate the destination.
2. Compare complete content.
3. Switch discovery paths.
4. Validate each target.
5. Remove the old source only when recovery is no longer needed.

Never merge divergent candidate sources automatically.

## Progressive disclosure

Keep the main `SKILL.md` focused on routing and execution; move detailed material into references loaded on demand. Every piece of guidance lives in exactly one file. Size limits and linking mechanics are in `format-reference.md`.

## Deterministic operations

Prefer a tested script when repository detection, hashing, migration, or validation must produce the same result across harnesses. Keep judgment-heavy design and review work in instructions.

## Least privilege

Grant only the tools, filesystem access, network access, sandbox mode, and lifecycle hooks required by the component. Translate permissions explicitly between harnesses; do not assume similarly named fields are equivalent.

## Index as derived architecture

The filesystem is the source of truth for what exists. `.agent-smith/index.json` records the logical graph, adapters, targets, and accepted gaps.

Rebuild the index from the filesystem, then preserve only intentional decisions such as accepted gaps. Never use the index to hide missing files or drift.

## User instructions are authoritative

Repository instructions and explicit user preferences override these defaults. Report conflicts before acting, especially when they would create duplication or reduce portability.

## Anti-patterns

| Anti-pattern | Risk | Preferred approach |
|---|---|---|
| Copying the same skill into three directories | Silent drift | Canonical directory plus discovery adapters |
| Treating all plugin schemas as interchangeable | Invalid packages | Native manifests around shared skills |
| Inferring targets from `AGENTS.md` alone | False detection | Use manifests and harness directories |
| Dropping unsupported fields | False parity | Record an explicit gap |
| Matching marketplace plugins by array position | Cross-wired plugins | Normalize by local source path |
| Following external marketplace sources | Unexpected mutation | Mark external entries unverified |
| Hardcoded harness tool names in shared skills | Runtime failure | Describe intent or use adapters |
| Unverified symlink replacement | Data loss | Copy, hash, switch, validate |
