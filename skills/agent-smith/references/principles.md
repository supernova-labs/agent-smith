# Skill Design Principles

These are the architecture principles that govern well-designed Claude Code skills, agents, and plugins. Apply these when creating, reviewing, or refactoring skill layers.

---

## Single Responsibility

Each skill does one thing well. A skill should have a clear, focused purpose that you can describe in one sentence.

**Test**: "Can you describe what this skill does in one sentence?"

If the answer requires "and" to connect two unrelated actions, the skill should be split. A skill named `deploy-and-lint` is a red flag. `deploy` and `lint` are separate concerns.

Good: "Reviews Python code for security vulnerabilities."
Bad: "Reviews code, generates tests, and deploys to staging."

---

## Appropriate Granularity

Skills should not be too micro (just wrapping a single tool call) or too mega (doing everything). The sweet spot is a coherent workflow with 3-7 logical steps.

**Signs the skill is too small**:
- It is a thin wrapper around one tool call (e.g., a skill that just runs `git status`)
- It requires no decision-making or orchestration
- It could be replaced by a one-line alias

**Signs the skill is too large**:
- It needs multiple unrelated arguments to cover its scope
- Different users invoke it for completely different purposes
- It regularly exceeds the 500-line rule
- It contains large blocks of domain knowledge inline

**Right-sized examples**:
- A skill that discovers project structure, analyzes conventions, and generates a specification
- A skill that reads a design doc, plans implementation steps, and writes a task list

---

## Composition over Duplication

Skills should reference shared supporting files rather than copy content. If two skills need the same reference material, extract it to a shared file and load it with `Read`.

```
# In SKILL.md
Read ${CLAUDE_SKILL_DIR}/shared-conventions.md
```

This keeps each skill focused on orchestration while domain knowledge lives in one authoritative place. When the reference material changes, every skill that loads it gets the update automatically.

---

## Description Optimization

The `description` field in frontmatter drives auto-trigger matching. Claude uses it to decide whether to invoke a skill when the user's request matches.

**Rules**:
- Front-load the action verb and key use case
- Be specific and concrete
- Max 250 characters recommended
- Include trigger phrases the user might say

Good: `"Generate unit tests for Python functions using pytest conventions"`
Bad: `"Testing helper"`

Good: `"Review pull request changes for bugs, style issues, and missing tests"`
Bad: `"Code reviewer"`

---

## Naming Conventions

- Skills: `kebab-case` directory names (e.g., `review-pr`, `generate-tests`)
- Agents: `kebab-case` filenames (e.g., `code-reviewer.md`)
- Directories: `kebab-case` throughout
- No spaces, no uppercase, no underscores
- Name should clearly convey what the skill does without reading the description

---

## Isolation Strategy

Use `context: fork` for skills that:
- Do heavy exploration or search across many files
- Produce large output that would pollute the main conversation
- Perform analysis that the user only needs the summary of

Do NOT fork skills that:
- Create or edit files (the user needs to see the changes in main context)
- Are simple, short-running operations
- Need to maintain conversational state with the user

---

## Minimal Tool Permissions

Use `allowed-tools` to restrict what a skill can access. Follow the principle of least privilege.

- A read-only audit skill should not have `Write` or `Edit` access
- A documentation skill does not need `Bash` access
- A search skill does not need `Edit` access

If a skill needs broad access, question whether it is doing too much.

---

## The 500-Line Rule

SKILL.md instruction adherence drops noticeably past 500 lines. If your skill is growing beyond this threshold:

1. Extract domain knowledge into supporting files (loaded via `Read`)
2. Extract templates into separate files
3. Keep SKILL.md focused on orchestration logic and decision flow

---

## Supporting File Pattern

The split is intentional:
- **SKILL.md**: Flow logic, decision trees, step sequencing, user interaction
- **Supporting files**: Domain knowledge, templates, reference material, schemas, examples

Supporting files are loaded on-demand with `Read ${CLAUDE_SKILL_DIR}/filename`. They are not preloaded, so the skill only pays the context cost when it actually needs them.

---

## Index as Architecture Documentation

The `agent-smith-index.json` is committed to the repo and serves as a machine-readable map of the component graph. It enables:
- Auditing what exists and what each component does
- Detecting redundancy between skills
- Gap analysis for missing capabilities
- Understanding relationships between components

Always keep the index updated after any create, modify, or delete operation.

---

## User Instructions are Additive

The user may pass additional style guides, conventions, or constraints via arguments or CLAUDE.md. These are additive:
- Never override user preferences with built-in defaults
- Merge user conventions with the skill's principles
- When there is a conflict, user preferences take priority

---

## Workflow Chains

When skills form a pipeline (e.g., discover -> design -> plan -> implement):
- Document the chain in the index via `relationships`
- Each skill in the chain should be independently useful
- Each skill should be aware of its position (what comes before, what comes after)
- Pass state between skills via files, not assumptions about conversation history

---

## Anti-Patterns

Avoid these common mistakes:

| Anti-Pattern | Problem | Fix |
|---|---|---|
| Vague description | Skill never auto-triggers | Front-load verbs and specifics |
| Over-forking | User loses visibility into what happened | Only fork for heavy exploration |
| Inline domain knowledge | SKILL.md bloats past 500 lines | Extract to supporting files |
| Missing error handling | Skill fails silently on edge cases | Add explicit checks and fallback paths |
| Hardcoded paths | Skill breaks in different project structures | Use `${CLAUDE_SKILL_DIR}` and relative references |
| Duplicate content | Changes in one place missed in another | Use shared supporting files |
| Too many arguments | Skill is doing too many things | Split into focused skills |
| No index entry | Skill is invisible to auditing | Always update the index |
| Overly broad tool access | Security risk, unexpected side effects | Use minimal `allowed-tools` |
| Ignoring user conventions | Output clashes with project style | Always merge user preferences |
