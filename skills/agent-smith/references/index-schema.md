# agent-smith-index.json Schema

Machine-readable map of the component graph for skill layer projects.

---

## Purpose

The index file serves as the single source of truth for what components exist, where they live, and how they relate to each other. It enables:

- **Auditing**: What skills, agents, hooks, and scripts exist in this project
- **Redundancy detection**: Finding overlapping or duplicate skills
- **Gap analysis**: Identifying missing capabilities in a workflow
- **Relationship mapping**: Understanding which components depend on or trigger others
- **Validation**: Ensuring filesystem and index stay in sync

---

## Location

| Mode | Path |
|---|---|
| Project | `.claude/agent-smith-index.json` |
| Plugin | `agent-smith-index.json` (plugin root) |
| Marketplace | `agent-smith-index.json` (marketplace root) |

The file is committed to version control. It is not generated at runtime.

---

## Complete Schema

```json
{
  "version": "1.0",
  "mode": "project",
  "lastUpdated": "2026-04-07T12:00:00Z",

  "components": {
    "skills": [
      {
        "name": "review-pr",
        "path": "skills/review-pr/SKILL.md",
        "description": "Review pull request changes for bugs and style issues",
        "supportingFiles": [
          "skills/review-pr/checklist.md",
          "skills/review-pr/severity-levels.md"
        ],
        "model": "claude-sonnet-4-20250514",
        "context": "fork",
        "allowedTools": ["Read", "Grep", "Glob", "Bash"],
        "tags": ["code-quality", "review"]
      }
    ],

    "agents": [
      {
        "name": "code-reviewer",
        "path": "agents/code-reviewer.md",
        "description": "Specialized agent for deep code review",
        "triggeredBy": ["review-pr"],
        "tags": ["code-quality"]
      }
    ],

    "hooks": [
      {
        "event": "PreToolUse",
        "path": "hooks/hooks.json",
        "matcher": "Write",
        "command": "scripts/validate-write.sh",
        "description": "Validates file writes against project conventions"
      }
    ],

    "scripts": [
      {
        "name": "validate-write",
        "path": "scripts/validate-write.sh",
        "purpose": "Check that written files follow naming and structure conventions",
        "usedBy": ["hooks/hooks.json"]
      }
    ]
  },

  "relationships": [
    {
      "from": "skills/review-pr",
      "to": "agents/code-reviewer",
      "type": "triggers"
    },
    {
      "from": "skills/review-pr",
      "to": "skills/review-pr/checklist.md",
      "type": "references"
    },
    {
      "from": "hooks/PreToolUse:Write",
      "to": "scripts/validate-write",
      "type": "depends-on"
    }
  ],

  "plugins": [
    {
      "name": "plugin-a",
      "path": "plugins/plugin-a",
      "version": "1.0.0",
      "componentCounts": {
        "skills": 3,
        "agents": 1,
        "hooks": 2,
        "scripts": 1
      }
    }
  ]
}
```

---

## Field Reference

### Top-level fields

| Field | Type | Required | Description |
|---|---|---|---|
| `version` | string | Yes | Schema version. Currently `"1.0"`. Used for future migrations. |
| `mode` | enum | Yes | `"project"`, `"plugin"`, or `"marketplace"` |
| `lastUpdated` | string | Yes | ISO-8601 timestamp of last index update |

### components.skills[]

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Skill name (matches directory name) |
| `path` | string | Yes | Relative path to SKILL.md |
| `description` | string | Yes | Short description (from frontmatter or inferred) |
| `supportingFiles` | string[] | No | Relative paths to supporting files |
| `model` | string | No | Model override if specified |
| `context` | string | No | `"fork"` if isolated, omit otherwise |
| `allowedTools` | string[] | No | Tool restrictions if specified |
| `tags` | string[] | No | Categorical tags for grouping and search |

### components.agents[]

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Agent name (matches filename without extension) |
| `path` | string | Yes | Relative path to agent .md file |
| `description` | string | Yes | Short description |
| `triggeredBy` | string[] | No | Which skills or hooks invoke this agent |
| `tags` | string[] | No | Categorical tags |

### components.hooks[]

| Field | Type | Required | Description |
|---|---|---|---|
| `event` | string | Yes | Hook event name (e.g., `PreToolUse`, `Stop`) |
| `path` | string | Yes | Path to the hooks configuration file |
| `matcher` | string | No | Tool or pattern filter |
| `command` | string | Yes | Command or script that runs |
| `description` | string | No | What this hook does |

### components.scripts[]

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Script name |
| `path` | string | Yes | Relative path to the script |
| `purpose` | string | No | What the script does |
| `usedBy` | string[] | No | Which components reference this script |

### relationships[]

| Field | Type | Required | Description |
|---|---|---|---|
| `from` | string | Yes | Source component identifier |
| `to` | string | Yes | Target component identifier |
| `type` | enum | Yes | `"triggers"`, `"references"`, or `"depends-on"` |

### plugins[] (marketplace mode only)

| Field | Type | Required | Description |
|---|---|---|---|
| `name` | string | Yes | Plugin name |
| `path` | string | Yes | Relative path to plugin directory |
| `version` | string | No | Plugin version |
| `componentCounts` | object | No | Counts of skills, agents, hooks, scripts |

---

## Rebuild Rules

When rebuilding the index from scratch:

1. **Scan filesystem**: Walk the skills/, agents/, hooks/, scripts/, and bin/ directories
2. **Parse frontmatter**: Extract metadata from each SKILL.md and agent .md file
3. **Detect relationships**: Read file contents to find `Read`, `agent:`, and script references
4. **Detect supporting files**: List all non-SKILL.md files alongside each SKILL.md
5. **Aggregate**: Assemble into the schema structure
6. **Diff**: Compare rebuilt index with existing index to surface drift

---

## Validation Rules

Run these checks to ensure index integrity:

| Rule | Check |
|---|---|
| **Paths exist** | Every `path` in the index resolves to a file on disk |
| **No orphans** | Every skill/agent/hook/script on disk has an index entry |
| **No stale entries** | Every index entry has a corresponding file on disk |
| **No duplicate names** | No two components of the same type share a name |
| **Relationships valid** | Both `from` and `to` in each relationship resolve to known components |
| **Descriptions present** | Every skill and agent has a non-empty description |

---

## When to Update

The index must be updated:

- After **creating** a new skill, agent, hook, or script
- After **modifying** a component's frontmatter (name, description, model, tools, etc.)
- After **deleting** a component
- After **migrating** from legacy format to modern format
- After **renaming** or **moving** a component

On **audit**, rebuild the index from scratch and diff against the existing version to detect drift.
