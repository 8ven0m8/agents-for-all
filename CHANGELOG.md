# Changelog

All notable changes to Agents for All. Versions follow [Semantic Versioning](https://semver.org/):

- **Major** (2.0.0): an agent or skill is removed or renamed, or install commands change.
- **Minor** (1.1.0): new agents, new skills, or noticeably different agent behaviour.
- **Patch** (1.0.1): wording fixes and small corrections.

Claude Code and Codex only pick up an update when the version number changes, so every release bumps `VERSION`.

## [1.3.0] - 2026-12-22

### Added
- Demos on the docs site: a council debate, a goal taken from the CEO to reviewed work, and a review compared with plain Claude.
- `tools/check_repo.py` and a GitHub Actions workflow that check every agent, skill, link, manifest and version on each push and pull request.
- `tools/sync-upstream.py --resolved <agent>/<file>` to mark a conflict as merged by hand, and tests for the script.

### Changed
- 36 agents now put the answer in their reply. Before, many were told to reply with only a file path. They still write an artifact pyramid for work that needs files.

### Fixed
- `tools/sync-upstream.py` could damage files that aren't UTF-8, empty a file if a write failed, overwrite a conflict you had edited, bring back files you deleted, and never finish after a conflict. It now works on bytes, backs up every file it changes and tracks each conflict separately.
- Paperclip agents have a description.

## [1.2.4] - 2026-12-22

### Removed
- `claude/directory/design`, the edition made for Anthropic's plugin directory. The plugins are available from this repository's own marketplace; `design@agents-for-all` is unchanged.

## [1.2.3] - 2026-12-22

### Added
- `claude/directory/design`: an edition of the design plugin for Anthropic's plugin directory, named `agents-for-all-design`. It contains no scripts; the skills tell Claude how to do those steps itself. The full plugin in `claude/plugins/design` is unchanged.

## [1.2.2] - 2026-12-22

### Added
- Every Claude plugin now ships the Agents for All mascot as its directory listing icon (`.claude-plugin/icon.png`).

## [1.2.1] - 2026-12-22

### Changed
- Agents on the Opus and Sonnet tiers now use Claude Opus 5.6 and Claude Sonnet 5.6 (were 5.5) in the Hermes and ElizaOS packages. Haiku-tier agents are unchanged.

## [1.2.0] - 2026-12-21

### Added
- **Pi support.** `pi install git:github.com/8ven0m8/agents-for-all` installs every portable skill, all 44 agents and a `subagent` tool that runs each agent in its own isolated Pi session (alone, in parallel or chained). Two new commands: `/company <goal>` hands a goal to the CEO, and `/council <decision>` runs the four-member debate and vote. The subagent tool is vendored from the Pi examples (MIT, Earendil Inc.) and changed to find the bundled agents and list them for the model.
- `/help-skills` now knows Pi's `/skill:name` form.

## [1.1.0] - 2026-12-21

### Added
- **CEO hands work to the orchestrator.** Tell the CEO what you want done; it writes a mandate (goal, constraints, what done looks like) and delegates it to the orchestrator, which routes it to specialists. In Hermes this goes through a Kanban card; on other platforms the CEO delegates to the `orchestrator` agent directly.
- **Every agent follows the same working habits.** All 39 non-council agents now have *Token hygiene* rules (read only what's needed, keep output short, batch lookups) and *Handing off* rules (finish multi-session work with a handoff, build on handoffs you receive). Engineering roles get a code-specific version of the token rules.
- **`handoff-doc` for everyone.** All 39 non-council agents now carry the `handoff-doc` skill. Previously 21 did.
- **`tools/sync-upstream.py`** pulls improvements from magnus919/hermes-profiles with a three-way merge, so your own changes survive. Dry run by default.
- `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md`, issue templates and a pull request template.
- A favicon and a small mascot on the docs site.

### Fixed
- **Debugger and SRE get `systematic-debugging` again.** The upstream agents list it as a core skill, but the exporter skipped it because Hermes also ships a skill with that name.

## [1.0.0] - 2026-12-21

### Added
- First public release: 44 agents in six teams (council, executives, engineering, planning, research and writing, design).
- Native packages for Hermes, Claude Code, Claude Cowork, Codex, OpenClaw, Paperclip (Claude and Hermes runtimes), ElizaOS and Grok Bot, all generated from one source by `build.py`.
- `/help-skills` on every platform that supports skills.
- Documentation site with install guides, an interactive org chart and searchable agent and skill catalogs; responsive layout and dark mode.

[1.3.0]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.3.0
[1.2.4]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.2.4
[1.2.3]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.2.3
[1.2.2]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.2.2
[1.2.1]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.2.1
[1.2.0]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.2.0
[1.1.0]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.1.0
[1.0.0]: https://github.com/8ven0m8/agents-for-all/releases/tag/v1.0.0
