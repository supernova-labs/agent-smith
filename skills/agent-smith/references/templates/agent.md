---
name: {{AGENT_NAME}}
description: {{WHAT_THIS_AGENT_DOES}}
# model: opus              # Uncomment for complex reasoning
# effort: high             # low | medium | high | max
# maxTurns: 10             # Limit agent iterations
# tools:                   # Restrict to specific tools
#   - Read
#   - Grep
#   - Glob
---

<!-- TEMPLATE INSTRUCTIONS
  Agents are sub-agents invoked by skills or other agents.
  They run in a forked context and return a result.

  Frontmatter fields:
    - name:        Agent identifier, referenced from skills or other agents
    - description: One-line summary of what this agent does
    - model:       Override the default model for this agent
    - effort:      Reasoning effort level (low/medium/high/max)
    - maxTurns:    Cap on how many tool-use turns the agent can take
    - tools:       Whitelist of tools available to the agent
-->

## Role

{{BRIEF_DESCRIPTION_OF_AGENT_ROLE_AND_WHEN_INVOKED}}

<!-- Explain this agent's responsibility and what triggers its execution. -->

## Input

{{WHAT_THIS_AGENT_RECEIVES_AS_CONTEXT}}

<!-- Describe the data or context passed to this agent when it is invoked. -->

## Process

1. {{STEP_1}}
2. {{STEP_2}}
3. {{STEP_3}}

<!-- Ordered steps the agent follows. Keep each step concrete and actionable. -->

## Output

{{WHAT_THIS_AGENT_RETURNS — be specific about format and content}}

<!-- Define the exact shape of the response: structured data, summary text,
     file paths, etc. The caller depends on a predictable output format. -->

## Constraints

- {{BOUNDARY_1}}
- {{BOUNDARY_2}}

<!-- Hard limits on what the agent must not do.
     Examples: "Do not modify any files", "Limit search to src/ directory",
     "Return results in under 5 tool calls". -->
