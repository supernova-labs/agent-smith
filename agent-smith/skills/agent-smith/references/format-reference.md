# Portable Agent Skills Format

Use this reference for content shared by Claude Code, Codex, and Cursor. Read `harness-reference.md` before adding vendor extensions.

## Directory layout

```text
skill-name/
├── SKILL.md
├── agents/               # Optional product metadata
├── scripts/              # Deterministic helpers
├── references/           # Material loaded on demand
└── assets/               # Resources copied or used in output
```

Only `SKILL.md` is required. Keep supporting files inside the skill directory so the whole capability remains installable.

## Portable frontmatter

```yaml
---
name: review-pr
description: Review pull requests for correctness, security, and missing tests. Use when checking a PR or branch before merge.
---
```

Common Agent Skills fields:

| Field | Required | Purpose |
|---|---:|---|
| `name` | Yes | Stable lowercase kebab-case identifier matching the directory |
| `description` | Yes | Capability and trigger conditions |
| `license` | No | License name or bundled license reference |
| `compatibility` | No | Required environment or product constraints |
| `metadata` | No | String-to-string auxiliary metadata |
| `allowed-tools` | No | Experimental pre-approved tool declaration |

For maximum portability, use only `name` and `description` unless another common field is necessary.

Do not place harness-specific invocation instructions in the description. The description should mean the same thing in every target.

## Body

Write instructions in imperative form. Include only workflow knowledge the agent needs after the skill triggers. State intent and invariants rather than micro-steps; reserve numbered sequences for orderings that must not vary (see "Write for capable models" in `principles.md`).

Recommended structure:

```markdown
# Review pull requests

## Inspect

Identify the base branch and gather the diff.

## Evaluate

Read `references/review-checklist.md` and assess each changed path.

## Report

Lead with actionable findings and cite affected files.
```

Avoid hardcoded tool names such as `AskUserQuestion`, `Explore`, `Read`, or `Edit` in shared instructions. State the operation to perform unless a specific executable or protocol is essential.

## Arguments and invocation

Do not assume every harness exposes `$ARGUMENTS` or positional slash-command variables. Describe how to derive input from the user's current request. A harness adapter may add invocation-specific hints when its format supports them.

## Resource paths

Use paths relative to the skill directory in prose and links:

```markdown
Read `references/policy.md` before evaluating the request.
Run `python3 scripts/check.py <target>` when deterministic validation is needed.
```

At runtime, resolve the directory containing the active `SKILL.md`. Do not require `${CLAUDE_SKILL_DIR}`, `${PLUGIN_ROOT}`, or another vendor variable in shared content.

## Progressive disclosure

- Keep `SKILL.md` below 500 lines.
- Link optional references directly from `SKILL.md`.
- State exactly when each reference is needed.
- Add a table of contents to reference files longer than about 100 lines.
- Do not duplicate the same instructions across files.

## Scripts

Use scripts for repeated, deterministic, or fragile operations. Scripts must:

- Declare their runtime requirements.
- Resolve their own location rather than assuming the current directory.
- Accept explicit target paths.
- Avoid product-specific environment variables unless the script is itself an adapter.
- Produce useful exit codes and machine-readable output when automation benefits.
- Be tested with representative success and failure cases.

## Harness extensions

Fields such as model selection, invocation visibility, context forking, tool allowlists, hooks, path globs, and agent delegation differ between products.

When an extension is required:

1. Confirm support in the target harness.
2. Keep the portable skill behavior understandable without the field.
3. Put the extension in a native adapter when possible.
4. If it must remain in shared frontmatter, document which harnesses ignore or reject it.
5. Record semantic loss as a compatibility gap.

## Validation checklist

- Directory and `name` match.
- `name` is lowercase kebab-case and under 64 characters.
- `description` contains capability and trigger context.
- All referenced paths resolve inside the skill directory.
- Shared content contains no required vendor-only variables.
- Scripts execute successfully.
- `SKILL.md` remains below 500 lines.
- Each selected harness discovers the same canonical content.
