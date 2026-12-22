# Agents for All

**44 ready-made AI agents, organised as a company, that install natively into Hermes, Claude Code, Claude Cowork, Codex, Pi, OpenClaw, Paperclip, ElizaOS and Grok Bot.**

📖 **Docs, install guides and the full agent and skill catalog: [agents.pranjalsapkota.com.np](https://agents.pranjalsapkota.com.np)**

## What this is

Instead of one assistant with hundreds of skills, you get a team: a CEO and eight executives, ten engineers, nine architects and planners, nine researchers and writers, two designers, and a five-member **Democratic Council** that debates and votes on hard decisions. Every agent has a written personality (its operating principles, communication style and decision rules) and the methodology skills its job needs.

## `/help-skills`

Every install includes one command that answers "what can I actually do here?":

```
/help-skills
```

It lists every skill available in your current session in two sections. **Important** holds the everyday ones: the grill → spec → tickets → implement → TDD → code review workflow, plus each team's core methodology. **Others** holds everything else, grouped by plugin or category. Only skills that really exist in your session are shown. In Codex the command is `$help-skills`.

## Install in one minute

| Platform | Command |
|---|---|
| **Claude Code** | `claude plugin marketplace add 8ven0m8/agents-for-all`, then `claude plugin install engineering@agents-for-all` (plus any other team, and `help-skills@agents-for-all`) |
| **Codex** | `codex plugin marketplace add 8ven0m8/agents-for-all`, `codex plugin add engineering@agents-for-all`, then `codex/install-agents.sh` for the agents |
| **Pi** | `pi install git:github.com/8ven0m8/agents-for-all`, then `/company`, `/council` or ask Pi to delegate to any agent |
| **Hermes** | `git clone` this repo, then `hermes/install-all.sh` |
| **Claude Cowork** | Upload a team zip from [`claude/dist/`](claude/dist) under Customize → Plugins |
| **OpenClaw** | `openclaw templates add ./openclaw/<agent>`, or `openclaw/install-all.sh` |
| **Paperclip** | `paperclipai company import 8ven0m8/agents-for-all/paperclip/claude` (or `/paperclip/hermes`) |
| **ElizaOS** | `elizaos start --character elizaos/characters/<agent>.json` |
| **Grok Bot** | Paste `grok-bot/<agent>/BOT.md` into a new Bot, then save its skills |

Step-by-step guides, and what each platform does and doesn't support, are in the [docs](https://agents.pranjalsapkota.com.np/#install).

## How it differs from other skill packs

- **Whole agents, not loose skills.** 44 roles with distinct personalities, reporting lines and the right skills for each job, so you ask the CTO or the reviewer, not a generalist.
- **One source, nine platforms.** Every format is generated from the same agents, so moving between tools doesn't mean starting over.
- **Used, not just written.** The agents ran real work, and their skills were refined along the way.
- **A council for decisions.** Optimist, skeptic, realist and ethicist argue it out, a chair runs the vote, and you get a verdict with the reasoning.

## The teams

| Team | Agents |
|---|---|
| Council | chair, optimist, skeptic, realist, ethicist |
| Executives | CEO, CFO, CTO, COO, CMO, CPO, CHRO, CLO, chief of staff |
| Engineering | backend, frontend, platform, data, ML, SRE, security, QA, debugger, open-source contributor |
| Planning | technical architect, data architect, implementation planner, spec-driven development, product manager, orchestrator, Kanban strategist, reviewer, verifier |
| Research and writing | researcher, data scientist, wonderer, writer, editor, copy editor, technical writer, SEO specialist, curator |
| Design | UX designer, brand designer |

## What skills are included

85 skills in the open `SKILL.md` format:

- **56 methodology skills** from [magnus919/hermes-profiles](https://github.com/magnus919/hermes-profiles): executive strategy, financial modelling, architecture (C4, ADRs, arc42), backend, frontend, platform, data and ML engineering, SRE, security audits, QA, research, editing, SEO, UX and brand design.
- **24 engineering workflow skills** from [mattpocock/skills](https://github.com/mattpocock/skills): `grill-me`, `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `tdd`, `code-review`, `improve-codebase-architecture`, `handoff-doc` and more.
- **Original to this project:** `help-skills`, the council chair's debate procedure, and three skills learned on the job.

On top of the skills, every agent outside the council shares two working habits: **token hygiene** (read only what's needed, keep output short) and **handing off** (finish multi-session work with `handoff-doc`, build on the handoffs you receive). Give the **CEO** a goal and it writes a mandate and hands it to the **orchestrator**, which routes the work to specialists.

Browse and search them all in the [skill catalog](https://agents.pranjalsapkota.com.np/#skills).

## Repository layout

```
hermes/            Hermes agent distributions (the source format)
claude/plugins/    6 team plugins + help-skills (Claude Code, Cowork, Codex)
claude/dist/       the same plugins as zips for Cowork
codex/             custom agent files + install script
pi/                Pi skills, agents and subagent tool (package.json at the root)
openclaw/          OpenClaw templates
paperclip/         company packages (claude_local and hermes_local)
elizaos/           character files
grok-bot/          setup messages + skills
docs/              the documentation site
tools/             upstream sync (sync-upstream.py) and the automatic check (check_repo.py)
build.py           regenerates every platform folder from Hermes
```

The platform folders and `docs/catalog.json` are generated. To change an agent, change it in Hermes and run `python3 build.py`.

## Demos

Real runs with full transcripts: [a council debate](docs/demos/council.md), [a goal taken from the CEO to reviewed work](docs/demos/company.md), and [our reviewer compared with plain Claude](docs/demos/review.md).

## Updates

Releases are versioned; see [CHANGELOG.md](CHANGELOG.md). Claude Code and Codex update automatically when the version changes. On other platforms, pull and reinstall.

The original agents keep improving upstream. `tools/sync-upstream.py` pulls those improvements with a three-way merge that keeps your own edits (dry run unless you pass `--apply`) and backs up every file it changes.

## Contributing

Improvements are welcome. Agents and skills are edited in `hermes/`; everything else is generated. Read [CONTRIBUTING.md](CONTRIBUTING.md), use the issue templates for new agents and skill changes, and report security problems privately as described in [SECURITY.md](SECURITY.md).

## License

MIT, see [LICENSE](LICENSE). Bundled third-party skills keep their own licenses; see [NOTICE.md](NOTICE.md).
