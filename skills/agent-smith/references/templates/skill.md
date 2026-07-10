---
name: {{SKILL_NAME}}
description: {{ACTION_VERB}} {{SPECIFIC_USE_CASE}} — {{CONTEXT_OR_TRIGGER}}
argument-hint: [{{ARGUMENT_DESCRIPTION}}]
# model: opus                    # Uncomment for complex reasoning tasks
# context: fork                  # Uncomment for isolated execution (heavy exploration, large output)
# allowed-tools: Read Grep Glob  # Uncomment to restrict tool access
# disable-model-invocation: true # Uncomment to prevent auto-invocation (for side-effect skills)
# paths:                         # Uncomment to restrict to specific file patterns
#   - "src/**/*.ts"
---

<!-- TEMPLATE INSTRUCTIONS
  Placeholders use the format {{PLACEHOLDER_NAME}}.
  Replace all {{...}} values with your actual content.

  Frontmatter fields:
    - name:              Skill identifier, used as the slash command (e.g., "review-pr")
    - description:       One-line summary shown in skill listings. Format: verb + use case + context
    - argument-hint:     Hint shown to users about expected arguments
    - model:             Override the default model (opus for complex reasoning)
    - context:           "fork" runs the skill in an isolated sub-agent context
    - allowed-tools:     Whitelist of tools this skill can use
    - disable-model-invocation: Prevents Claude from auto-triggering this skill
    - paths:             Glob patterns that scope when this skill is relevant
-->

## Purpose

{{ONE_PARAGRAPH_EXPLAINING_WHAT_THIS_SKILL_DOES_AND_WHEN_TO_USE_IT}}

<!-- Describe the problem this skill solves and the typical scenario where a user would invoke it. -->

## Input

$ARGUMENTS

{{DESCRIBE_EXPECTED_INPUT_AND_DEFAULTS_IF_EMPTY}}

<!-- $ARGUMENTS is replaced at runtime with whatever the user passes after the slash command.
     Document what the skill expects (e.g., a file path, PR number, search query)
     and what it does when no arguments are provided. -->

## Execution

### Step 1: {{NAME}}
{{INSTRUCTIONS}}

### Step 2: {{NAME}}
{{INSTRUCTIONS}}

### Step 3: {{NAME}}
{{INSTRUCTIONS}}

<!-- Break the skill into clear, sequential steps.
     Each step should be specific enough that Claude can follow without ambiguity.
     Add or remove steps as needed. -->

## Guidelines

- {{KEY_RULE_1}}
- {{KEY_RULE_2}}
- {{KEY_RULE_3}}

<!-- Rules that constrain how the skill behaves.
     Examples: "Never modify files outside src/", "Always confirm before deleting",
     "Prefer editing existing files over creating new ones". -->

## Error Handling

- If {{CONDITION}}: {{RECOVERY_ACTION}}
- If input is ambiguous: use AskUserQuestion with structured options

<!-- Define how the skill should recover from common failure modes.
     Be explicit about fallback behavior so Claude does not guess. -->
