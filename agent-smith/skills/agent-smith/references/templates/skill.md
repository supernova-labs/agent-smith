---
name: {{SKILL_NAME}}
description: {{ACTION_AND_USE_CASE}} Use when {{TRIGGER_CONTEXT}}.
---

# {{DISPLAY_NAME}}

{{ONE_SENTENCE_PURPOSE}}

## Prepare

{{DISCOVERY_AND_INPUT_INSTRUCTIONS}}

## Execute

{{WORKFLOW_INTENT_AND_KEY_DECISIONS}}

## Validate

{{VERIFICATION_AND_FAILURE_HANDLING}}

## Constraints

- {{BOUNDARY_1}}
- {{BOUNDARY_2}}

<!--
Keep shared frontmatter portable. Put harness-specific models, invocation controls,
hooks, or delegation settings in native adapters. Resolve bundled files relative
to this skill directory. Add references/, scripts/, or assets/ only when needed.
Write for capable models: state intent and invariants instead of numbered
micro-steps, add an explicit rule only for a real failure mode, and avoid
aggressive trigger language such as "CRITICAL" or "You MUST".
-->
