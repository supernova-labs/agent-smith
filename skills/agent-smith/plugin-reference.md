# Plugin and Marketplace Reference

Structure and configuration reference for Claude Code plugins and marketplaces.

---

## Plugin Directory Layout

```
my-plugin/
  .claude-plugin/
    plugin.json              # Plugin manifest (required)
  skills/
    <skill-name>/
      SKILL.md               # Skill instructions
      *.md                   # Supporting files
  agents/
    <agent-name>.md          # Agent definitions
  hooks/
    hooks.json               # Hook configuration
  scripts/
    helper.sh                # General-purpose scripts
  bin/
    cli-tool                 # Added to PATH automatically
  .mcp.json                  # MCP server configuration (optional)
  .lsp.json                  # LSP server configuration (optional)
  settings.json              # Plugin settings (optional)
  README.md                  # Documentation
```

---

## plugin.json Schema

```json
{
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "What this plugin does",
  "author": { "name": "Your Name" },
  "homepage": "https://example.com",
  "repository": "https://github.com/user/repo",
  "license": "MIT",
  "keywords": ["testing", "automation"],
  "commands": {},
  "agents": {},
  "skills": {},
  "hooks": {},
  "mcpServers": {},
  "lspServers": {},
  "outputStyles": {},
  "userConfig": {
    "API_KEY": {
      "description": "API key for the service",
      "sensitive": true
    },
    "DEFAULT_BRANCH": {
      "description": "Default git branch name",
      "sensitive": false
    }
  },
  "channels": {}
}
```

**Key fields**:

| Field | Required | Notes |
|---|---|---|
| `name` | Yes | Must be kebab-case. Used for namespacing. |
| `version` | No | Semver recommended |
| `description` | No | Short summary of the plugin |
| `author` | No | **Must be an object**: `{ "name": "..." }`. A plain string will fail schema validation. |
| `userConfig` | No | Defines user-configurable values. Fields with `sensitive: true` are stored in the system keychain. |
| `channels` | No | Distribution channels (e.g., stable, beta) |

---

## Marketplace Directory Layout

A marketplace is a registry that bundles multiple plugins.

```
my-marketplace/
  .claude-plugin/
    marketplace.json         # Marketplace manifest (required)
  plugins/
    plugin-a/
      .claude-plugin/
        plugin.json
      skills/
      agents/
    plugin-b/
      .claude-plugin/
        plugin.json
      skills/
```

---

## marketplace.json Schema

```json
{
  "name": "my-marketplace",
  "owner": { "name": "Your Org" },
  "metadata": {
    "description": "Collection of productivity plugins",
    "homepage": "https://example.com"
  },
  "plugins": [
    {
      "name": "plugin-a",
      "source": "./plugins/plugin-a",
      "description": "What plugin-a does",
      "version": "1.0.0",
      "author": { "name": "Author Name" },
      "strict": false
    },
    {
      "name": "plugin-b",
      "source": {
        "source": "github",
        "repo": "owner/repo",
        "ref": "main",
        "sha": "abc123"
      },
      "description": "What plugin-b does"
    }
  ]
}
```

**IMPORTANT**: Both `owner` in marketplace.json and `author` in plugin.json **must be objects** (e.g., `{ "name": "..." }`), never plain strings. Using a string will cause schema validation errors when users try to add the marketplace.

---

## Plugin Sources

Plugins in a marketplace can be sourced from multiple locations:

| Source Type | Format | Example |
|---|---|---|
| Relative path | String path | `"./plugins/my-plugin"` |
| GitHub | Object | `{"source": "github", "repo": "owner/repo", "ref": "main", "sha": "abc123"}` |
| Git URL | String URL | `"https://github.com/owner/repo.git"` |
| Git subdirectory | Object | `{"source": "git-subdir", "url": "...", "path": "packages/plugin"}` |
| npm | Object | `{"source": "npm", "package": "@scope/plugin"}` |

---

## Legacy Format

The `commands/` directory is the old format for defining slash commands. The modern format uses `skills/`.

| Feature | commands/ (legacy) | skills/ (modern) |
|---|---|---|
| Slash commands | Yes | Yes |
| Supporting files | No | Yes |
| Auto-discovery | No | Yes (via description) |
| Frontmatter config | No | Yes |
| Variables | Limited | Full ($ARGUMENTS, $N, etc.) |

If you encounter a `commands/` directory, consider migrating to `skills/` for full feature support.

---

## Environment Variables

Available during plugin execution:

| Variable | Description |
|---|---|
| `${CLAUDE_PLUGIN_ROOT}` | Absolute path to the plugin's install directory |
| `${CLAUDE_PLUGIN_DATA}` | Persistent data directory for the plugin (survives updates) |
| `${CLAUDE_SKILL_DIR}` | Absolute path to the current skill's directory |
| `${CLAUDE_SESSION_ID}` | Unique identifier for the current session |

---

## Distribution

**Installing plugins**:
```bash
# From marketplace
claude marketplace add <marketplace-source>
claude plugin install <plugin-name>

# Direct install
claude plugin install <github-url>
claude plugin install <local-path>
```

**Installation scopes**:

| Scope | Location | Applies to |
|---|---|---|
| `user` | `~/.claude/plugins/` | All projects for this user |
| `project` | `.claude/plugins/` | This project only |
| `local` | Local path reference | Development / testing |
| `managed` | Org-managed | Enforced by organization policy |

---

## Namespacing

When a plugin is installed, its skills are invoked with a namespace prefix:

```
/plugin-name:skill-name [arguments]
```

This prevents collisions between plugins that define skills with the same name. Project-level skills (in `.claude/skills/`) do not have a namespace prefix.

---

## Setup from Scratch

### Creating a new plugin

1. Create the directory structure:
   ```bash
   mkdir -p my-plugin/.claude-plugin my-plugin/skills my-plugin/agents
   ```

2. Create the plugin manifest:
   ```bash
   # my-plugin/.claude-plugin/plugin.json
   {
     "name": "my-plugin",
     "version": "0.1.0",
     "description": "Description of what this plugin does"
   }
   ```

3. Create your first skill:
   ```bash
   mkdir my-plugin/skills/my-skill
   # Create my-plugin/skills/my-skill/SKILL.md with frontmatter + instructions
   ```

4. Test locally:
   ```bash
   claude plugin install ./my-plugin
   ```

### Creating a new marketplace

1. Create the directory structure:
   ```bash
   mkdir -p my-marketplace/.claude-plugin my-marketplace/plugins
   ```

2. Create the marketplace manifest:
   ```bash
   # my-marketplace/.claude-plugin/marketplace.json
   {
     "name": "my-marketplace",
     "owner": { "name": "Your Name" },
     "plugins": []
   }
   ```

3. Add plugins as subdirectories under `plugins/` or reference external sources.

4. Register the marketplace:
   ```bash
   claude marketplace add ./my-marketplace
   ```
