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
  "dependencies": [
    "audit-logger",
    { "name": "secrets-vault", "version": "~2.1.0" }
  ],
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
| `dependencies` | No | Array of other plugins this plugin needs. See [Plugin Dependencies](#plugin-dependencies). |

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
  "allowCrossMarketplaceDependenciesOn": ["acme-shared"],
  "plugins": [
    {
      "name": "plugin-a",
      "source": "./plugins/plugin-a",
      "description": "What plugin-a does",
      "version": "1.0.0",
      "author": { "name": "Author Name" },
      "strict": false,
      "dependencies": [
        { "name": "audit-logger", "marketplace": "acme-shared" }
      ]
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

## Plugin Dependencies

A plugin can require other plugins by listing them in the `dependencies` array of its `plugin.json` (or in its marketplace entry). When a user installs the plugin, Claude Code resolves and installs the dependencies automatically and reports which were added at the end of the install output.

Requires Claude Code v2.1.110+. `claude plugin prune` requires v2.1.121+.

### Entry shapes

Each item in `dependencies` is either a bare string or an object:

```json
"dependencies": [
  "audit-logger",
  { "name": "secrets-vault", "version": "~2.1.0" },
  { "name": "shared-helpers", "marketplace": "acme-shared" }
]
```

| Field | Type | Description |
|---|---|---|
| `name` | string | Plugin name. Required. Resolves in the same marketplace as the declaring plugin by default. |
| `version` | string | Semver range (`~2.1.0`, `^2.0`, `>=1.4`, `=2.1.0`, hyphen and comparator ranges, `\|\|` chains). Resolves to the highest tag satisfying the range. Pre-releases are excluded unless the range opts in (e.g., `^2.0.0-0`). |
| `marketplace` | string | Resolve `name` from a different marketplace. Requires the root marketplace to opt in via `allowCrossMarketplaceDependenciesOn`. |

A bare string entry (e.g., `"audit-logger"`) tracks whatever the marketplace currently provides — fine for stable utilities, risky for things that may break.

### Why use a version constraint

Without a constraint, auto-update can move an upstream plugin under you and break the dependent. With `~2.1.0`, the dependent stays on the highest matching `2.1.x` patch and only moves when you publish a new version of the dependent with a wider range.

When several installed plugins constrain the same dependency, Claude Code intersects their ranges and resolves to the highest version satisfying all of them. Conflicts surface as `range-conflict` (see errors below).

### Cross-marketplace dependencies

Cross-marketplace deps are blocked by default. The **root marketplace** (the one hosting the plugin the user installs) must allow the target marketplace explicitly:

```json
{
  "name": "acme-tools",
  "owner": { "name": "Acme" },
  "allowCrossMarketplaceDependenciesOn": ["acme-shared"],
  "plugins": [...]
}
```

Trust does not chain — only the root marketplace's allowlist is consulted. Users can also satisfy the dependency by installing it manually first.

### Tagging releases for version resolution

Version constraints resolve against git tags on the marketplace repo. Tag each release as `{plugin-name}--v{version}`, where `{version}` matches the `version` in that commit's `plugin.json`. From the plugin directory:

```bash
claude plugin tag --push     # validates, then tags and pushes
claude plugin tag --dry-run  # see what would be tagged
```

The command validates plugin contents, requires `plugin.json` and the marketplace entry agree on the version, requires a clean working tree under the plugin directory, and refuses if the tag already exists. `git tag {plugin-name}--v{version}` works too if you keep things in sync manually.

The `{plugin-name}--v` prefix lets one marketplace repo host multiple plugins on independent version lines, and handles plugin names containing hyphens correctly.

For `npm`-source plugins, tag-based resolution does not apply — the constraint is still checked at load time, and the dependent is disabled with `dependency-version-unsatisfied` if the installed version is outside its range.

### Cleaning up auto-installed dependencies

Auto-installed deps stay on disk after the dependent is uninstalled. To remove orphans:

```bash
claude plugin prune                       # interactive, user scope
claude plugin prune --scope project       # or local
claude plugin prune --dry-run             # list without removing
claude plugin uninstall <plugin> --prune  # uninstall + clean orphans
```

Plugins the user installed directly are never pruned — only those auto-installed via another plugin's `dependencies`.

### Common dependency errors

Surface in `claude plugin list`, the `/plugin` UI, and `/doctor`. The affected plugin is disabled until resolved. Read programmatically via `claude plugin list --json` → `errors` field.

| Error | Meaning | Fix |
|---|---|---|
| `dependency-unsatisfied` | A declared dependency is not installed (or is disabled). | Run the `claude plugin install` command from the error. If its marketplace isn't configured, `claude plugin marketplace add` it. If disabled, enable it. |
| `dependency-version-unsatisfied` | Installed dependency's version is outside the declared range. | `claude plugin install <dependency>@<marketplace>` to re-resolve against current constraints. |
| `range-conflict` | Combined ranges have no satisfying version, invalid semver, or are too complex to intersect. | Uninstall/update one of the conflicting plugins, fix invalid `version`, simplify long `\|\|` chains, or ask upstream to widen its range. |
| `no-matching-tag` | No `{name}--v*` tag on the dependency repo satisfies the range. | Tag upstream releases using the convention above, or relax the range. |
| `cross-marketplace` | Dependency lives in a different marketplace not in the allowlist. | Add the target marketplace to `allowCrossMarketplaceDependenciesOn` in the root marketplace, or install the dependency manually first. |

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
