# Agent Smith Index Schema 2.0

`.agent-smith/index.json` records the logical component graph, canonical paths, harness adapters, accepted compatibility decisions, and normalized marketplace view.

The filesystem remains authoritative for files. Rebuild the index from disk and use the index to preserve intent that cannot be derived, such as accepted gaps.

## Location

Use `.agent-smith/index.json` at the repository root for project, plugin, and marketplace topologies.

Legacy readers recognize `.claude/agent-smith-index.json` and `agent-smith-index.json` and emit a migration warning.

## Complete shape

```json
{
  "schemaVersion": "2.0",
  "topology": "plugin",
  "targets": ["claude", "codex", "cursor"],
  "canonicalPaths": {
    "skills": "skills",
    "index": ".agent-smith/index.json"
  },
  "lastUpdated": "2026-07-22T12:00:00Z",
  "components": [
    {
      "id": "skill:review-pr",
      "type": "skill",
      "name": "review-pr",
      "canonicalPath": "skills/review-pr/SKILL.md",
      "description": "Review pull requests for correctness and risk"
    }
  ],
  "adapters": [
    {
      "componentId": "skill:review-pr",
      "harness": "claude",
      "status": "shared",
      "path": "skills/review-pr/SKILL.md",
      "sourcePath": "skills/review-pr"
    }
  ],
  "gaps": [
    {
      "componentId": "agent:reviewer",
      "harness": "codex",
      "capability": "plugin-bundled-agent",
      "reason": "The current Codex plugin package has no native bundled agent directory",
      "status": "accepted"
    }
  ],
  "marketplaces": []
}
```

## Top-level fields

| Field | Type | Required | Meaning |
|---|---|---:|---|
| `schemaVersion` | string | Yes | Must be `2.0` |
| `topology` | enum | Yes | `project`, `plugin`, or `marketplace` |
| `targets` | string[] | Yes | Selected `claude`, `codex`, and/or `cursor` harnesses |
| `canonicalPaths` | object | Yes | Repository-relative canonical roots |
| `lastUpdated` | string | Yes | UTC ISO-8601 timestamp |
| `components` | object[] | Yes | Logical components |
| `adapters` | object[] | Yes | Per-harness materializations |
| `gaps` | object[] | Yes | Explicit compatibility gaps |
| `marketplaces` | object[] | Yes | Normalized native catalogs |

## Components

Each component has:

| Field | Required | Meaning |
|---|---:|---|
| `id` | Yes | Stable `<type>:<name>` identifier; prefix with plugin identity when marketplace names collide |
| `type` | Yes | `skill`, `agent`, `hook`, `script`, `mcp`, `rule`, or another explicit type |
| `name` | Yes | Logical component name |
| `canonicalPath` | Yes | Repository-relative authoritative file or directory |
| `description` | No | Short purpose |
| `plugin` | Marketplace only | Logical plugin identifier |

Component paths must exist. IDs must be unique.

## Adapters

Each adapter has:

| Field | Required | Meaning |
|---|---:|---|
| `componentId` | Yes | Existing logical component |
| `harness` | Yes | `claude`, `codex`, or `cursor` |
| `status` | Yes | `shared`, `native`, `symlink`, or `copied` |
| `path` | Yes | Harness-visible artifact |
| `sourcePath` | No | Canonical source used to create the adapter |
| `sourceHash` | Copied | SHA-256 directory hash at synchronization time |

Status meanings:

- `shared`: the path is the canonical artifact consumed unchanged.
- `native`: the canonical artifact is specific to this harness.
- `symlink`: the path resolves to `sourcePath` inside the repository.
- `copied`: the path duplicates `sourcePath` and must match `sourceHash`.

Every component/target pair must have an adapter or a gap.

## Gaps

Each gap has `componentId`, `harness`, `capability`, `reason`, and `status`.

| Status | Validation |
|---|---|
| `unacknowledged` | Error; user has not accepted semantic loss |
| `accepted` | Warning; intentional limitation |
| `resolved` | Retained history; no active limitation |

The pre-write confirmation may change a listed gap from `unacknowledged` to `accepted`. Never accept a gap silently.

## Marketplaces

Each native catalog entry contains:

```json
{
  "harness": "cursor",
  "manifestPath": ".cursor-plugin/marketplace.json",
  "plugins": [
    {
      "name": "plugin-a",
      "sourceType": "local",
      "path": "plugins/plugin-a",
      "managed": true
    }
  ]
}
```

Preserve the original native manifest separately. The index stores only the normalized view needed for cross-catalog auditing.

## Rebuild rules

1. Inspect repository topology and targets.
2. Scan canonical component roots.
3. Parse descriptions and referenced resources.
4. Resolve symlinks without allowing repository escape.
5. Identify native adapters and copied fallbacks.
6. Recalculate copied hashes.
7. Normalize marketplaces by local source path.
8. Carry forward only still-applicable accepted gaps.
9. Diff the rebuilt index before writing.

## Validation rules

- Schema, topology, and targets are valid.
- Canonical paths and adapter paths exist.
- Component IDs are unique and adapter references resolve.
- Symlinks resolve to their recorded source inside the repository.
- Copied adapter and source hashes match.
- Every selected target is covered by adapter or accepted/resolved gap.
- Unacknowledged gaps fail validation.
- Marketplace plugin paths do not conflict.
- External marketplace entries are warnings because their content was not inspected.
