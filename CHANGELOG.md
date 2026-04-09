# Changelog

All notable changes to the Agent Smith plugin will be documented in this file.

Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
Versioning follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-04-07

### Added

- Initial release of the Agent Smith plugin
- Core `/agent-smith` slash command with natural language intent classification
- Three operating modes: Project, Plugin, and Marketplace
- Create flow for skills, agents, hooks, and scripts with built-in templates
- Review flow for evaluating components against architecture principles
- Audit flow for analyzing the full skill graph (redundancy, gaps, granularity)
- Setup flow for bootstrapping new plugins and marketplaces from scratch
- Migrate flow for converting legacy `commands/` to modern `skills/` format
- Validate flow with `scripts/validate.sh` (frontmatter, line count, naming, manifests, index)
- Index management via `agent-smith-index.json` (component graph, relationships, rebuild)
- Supporting reference files: principles, format spec, plugin reference, index schema
- Starter templates for skills, agents, hooks, and scripts
- Marketplace mode: validates each plugin individually
- Language-aware: responds in the user's language
