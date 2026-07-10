#!/usr/bin/env bash
set -euo pipefail

# validate.sh
# Purpose: Validate Claude Code skill layer artifacts (skills, agents, plugins, index)
# Usage: bash skills/agent-smith/scripts/validate.sh [target-dir]
#        If no target-dir is given, validates the current directory.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="${1:-.}"
TARGET="$(cd "$TARGET" && pwd)"

ERRORS=0
WARNINGS=0

error() { echo "  ERROR: $*" >&2; ERRORS=$((ERRORS+1)); }
warn()  { echo "  WARN:  $*"; WARNINGS=$((WARNINGS+1)); }
info()  { echo "  OK:    $*"; }
section() { echo ""; echo "=== $* ==="; }

# --- SKILL.md validation ---
validate_skill() {
    local skill_file="$1"
    local dir
    dir="$(dirname "$skill_file")"
    local name
    name="$(basename "$dir")"
    local lines
    lines=$(wc -l < "$skill_file")

    echo "  Checking skill: $name ($skill_file)"

    # Check frontmatter exists
    if ! head -1 "$skill_file" | grep -q '^---$'; then
        error "$name: Missing YAML frontmatter (must start with ---)"
        return
    fi

    # Extract frontmatter
    local frontmatter
    frontmatter=$(awk 'NR==1{next} /^---$/{exit} {print}' "$skill_file")

    # Check description exists
    if ! echo "$frontmatter" | grep -q '^description:'; then
        error "$name: Missing 'description' in frontmatter"
    else
        local desc_len
        desc_len=$(echo "$frontmatter" | grep '^description:' | sed 's/^description: *//' | wc -c)
        if [ "$desc_len" -gt 250 ]; then
            warn "$name: Description is ${desc_len} chars (recommended max 250)"
        fi
    fi

    # Check line count
    if [ "$lines" -gt 500 ]; then
        error "$name: SKILL.md is $lines lines (max 500)"
    elif [ "$lines" -gt 400 ]; then
        warn "$name: SKILL.md is $lines lines (consider splitting, max 500)"
    else
        info "$name: $lines lines"
    fi

    # Check naming convention (kebab-case)
    if echo "$name" | grep -qE '[A-Z_ ]'; then
        error "$name: Directory name must be kebab-case (no uppercase, underscores, or spaces)"
    fi
}

# --- Agent validation ---
validate_agent() {
    local agent_file="$1"
    local name
    name="$(basename "$agent_file" .md)"

    echo "  Checking agent: $name ($agent_file)"

    # Check frontmatter
    if ! head -1 "$agent_file" | grep -q '^---$'; then
        error "$name: Missing YAML frontmatter"
        return
    fi

    # Check naming
    if echo "$name" | grep -qE '[A-Z_ ]'; then
        error "$name: Agent filename must be kebab-case"
    fi
}

# --- Plugin manifest validation ---
validate_plugin_json() {
    local manifest="$1"
    echo "  Checking plugin manifest: $manifest"

    # Check valid JSON
    if ! python3 -c "import json; json.load(open('$manifest'))" 2>/dev/null; then
        error "Invalid JSON in $manifest"
        return
    fi

    # Check required fields
    local name
    name=$(python3 -c "import json; d=json.load(open('$manifest')); print(d.get('name',''))" 2>/dev/null)
    if [ -z "$name" ]; then
        error "$manifest: Missing required 'name' field"
    fi
}

# --- Marketplace manifest validation ---
validate_marketplace_json() {
    local manifest="$1"
    echo "  Checking marketplace manifest: $manifest"

    if ! python3 -c "import json; json.load(open('$manifest'))" 2>/dev/null; then
        error "Invalid JSON in $manifest"
        return
    fi

    local name
    name=$(python3 -c "import json; d=json.load(open('$manifest')); print(d.get('name',''))" 2>/dev/null)
    if [ -z "$name" ]; then
        error "$manifest: Missing required 'name' field"
    fi

    # Check plugins array exists
    local has_plugins
    has_plugins=$(python3 -c "import json; d=json.load(open('$manifest')); print('yes' if 'plugins' in d else 'no')" 2>/dev/null)
    if [ "$has_plugins" != "yes" ]; then
        error "$manifest: Missing 'plugins' array"
    else
        # Check plugin source paths exist
        python3 -c "
import json, os, sys
d = json.load(open('$manifest'))
base = os.path.dirname(os.path.dirname('$manifest'))
for p in d.get('plugins', []):
    src = p.get('source', '')
    if isinstance(src, str) and src.startswith('./'):
        full = os.path.join('$(dirname "$(dirname "$manifest")")', src)
        if not os.path.isdir(full):
            print(f'MISSING: {src}', file=sys.stderr)
" > /tmp/agent-smith-validate-$$.out 2>&1 || true
        while read -r line; do
            [ -n "$line" ] && error "$manifest: Plugin source path not found: $line"
        done < /tmp/agent-smith-validate-$$.out
        rm -f /tmp/agent-smith-validate-$$.out
    fi
}

# --- Index validation ---
validate_index() {
    local index_file="$1"
    local base_dir="$2"
    echo "  Checking index: $index_file"

    if ! python3 -c "import json; json.load(open('$index_file'))" 2>/dev/null; then
        error "Invalid JSON in $index_file"
        return
    fi

    # Check required top-level fields
    python3 -c "
import json, os, sys
idx = json.load(open('$index_file'))
base = '$base_dir'

if 'version' not in idx:
    print('ERROR: Missing version field', file=sys.stderr)
if 'mode' not in idx:
    print('ERROR: Missing mode field', file=sys.stderr)

# Check all component paths exist
for comp_type in ['skills', 'agents', 'hooks', 'scripts']:
    for comp in idx.get('components', {}).get(comp_type, []):
        path = comp.get('path', '')
        full = os.path.join(base, path)
        if path and not os.path.exists(full):
            print(f'ERROR: {comp_type} path not found: {path}', file=sys.stderr)

# Check skills have descriptions
for skill in idx.get('components', {}).get('skills', []):
    if not skill.get('description'):
        print(f'WARN: Skill {skill.get(\"name\",\"?\")} has no description', file=sys.stderr)
" > /tmp/agent-smith-validate-$$.out 2>&1 || true
    while read -r line; do
        if echo "$line" | grep -q '^ERROR:'; then
            error "$(echo "$line" | sed 's/^ERROR: //')"
        elif echo "$line" | grep -q '^WARN:'; then
            warn "$(echo "$line" | sed 's/^WARN: //')"
        fi
    done < /tmp/agent-smith-validate-$$.out
    rm -f /tmp/agent-smith-validate-$$.out
}

# --- Main ---
main() {
    echo "Agent Smith Validator"
    echo "Target: $TARGET"

    # Validate skills
    section "Skills"
    while read -r f; do
        validate_skill "$f"
    done < <(find "$TARGET" -name "SKILL.md" -not -path "*/.claude/*" -not -path "*/node_modules/*" 2>/dev/null)

    # Validate agents
    section "Agents"
    if [ -d "$TARGET/agents" ]; then
        while read -r f; do
            validate_agent "$f"
        done < <(find "$TARGET/agents" -name "*.md" 2>/dev/null)
    else
        echo "  No agents/ directory found (OK)"
    fi

    # Validate plugin manifest
    section "Plugin Manifest"
    if [ -f "$TARGET/.claude-plugin/plugin.json" ]; then
        validate_plugin_json "$TARGET/.claude-plugin/plugin.json"
    else
        echo "  No plugin.json found (OK for project mode)"
    fi

    # Validate marketplace manifest
    section "Marketplace Manifest"
    if [ -f "$TARGET/.claude-plugin/marketplace.json" ]; then
        validate_marketplace_json "$TARGET/.claude-plugin/marketplace.json"

        # Iterate and validate each plugin within the marketplace
        section "Marketplace Plugins"
        python3 -c "
import json
d = json.load(open('$TARGET/.claude-plugin/marketplace.json'))
for p in d.get('plugins', []):
    src = p.get('source', '')
    if isinstance(src, str):
        print(src)
" 2>/dev/null > /tmp/agent-smith-plugins-$$.out || true
        local plugin_src plugin_dir
        while read -r plugin_src; do
            plugin_dir="$TARGET/$plugin_src"
            if [ -d "$plugin_dir" ]; then
                echo ""
                echo "  --- Plugin: $(basename "$plugin_dir") ($plugin_dir) ---"
                # Validate plugin manifest
                if [ -f "$plugin_dir/.claude-plugin/plugin.json" ]; then
                    validate_plugin_json "$plugin_dir/.claude-plugin/plugin.json"
                else
                    error "$(basename "$plugin_dir"): Missing .claude-plugin/plugin.json"
                fi
                # Validate skills within plugin
                while read -r f; do
                    validate_skill "$f"
                done < <(find "$plugin_dir" -name "SKILL.md" -not -path "*/node_modules/*" 2>/dev/null)
                # Validate agents within plugin
                if [ -d "$plugin_dir/agents" ]; then
                    while read -r f; do
                        validate_agent "$f"
                    done < <(find "$plugin_dir/agents" -name "*.md" 2>/dev/null)
                fi
            else
                error "Plugin source directory not found: $plugin_src"
            fi
        done < /tmp/agent-smith-plugins-$$.out
        rm -f /tmp/agent-smith-plugins-$$.out
    else
        echo "  No marketplace.json found (OK)"
    fi

    # Validate index
    section "Index"
    local index_file=""
    if [ -f "$TARGET/agent-smith-index.json" ]; then
        index_file="$TARGET/agent-smith-index.json"
    elif [ -f "$TARGET/.claude/agent-smith-index.json" ]; then
        index_file="$TARGET/.claude/agent-smith-index.json"
    fi

    if [ -n "$index_file" ]; then
        validate_index "$index_file" "$TARGET"
    else
        echo "  No index file found (will be created on first /agent-smith use)"
    fi

    # Summary
    section "Summary"
    echo "  Errors:   $ERRORS"
    echo "  Warnings: $WARNINGS"

    if [ "$ERRORS" -gt 0 ]; then
        echo ""
        echo "FAILED: $ERRORS error(s) found."
        exit 1
    elif [ "$WARNINGS" -gt 0 ]; then
        echo ""
        echo "PASSED with $WARNINGS warning(s)."
        exit 0
    else
        echo ""
        echo "PASSED: All checks clean."
        exit 0
    fi
}

main
