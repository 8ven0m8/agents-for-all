# Contributing to Agents for All

Thanks for helping. Improvements to agents, skills, install steps and the docs are all welcome.

## How the repository works

Every agent is written once, as a Hermes agent, and `build.py` generates the other seven platforms from it. That decides where changes go:

| You want to change | Edit | Don't edit |
|---|---|---|
| An agent's personality | `hermes/<agent>/SOUL.md` | `claude/`, `codex/`, `openclaw/`, `paperclip/`, `elizaos/`, `grok-bot/` |
| A skill | `hermes/<agent>/skills/.../<skill>/` | the same generated folders |
| How a platform package is built | `build.py` | the generated output |
| The docs site | `docs/index.html` (`docs/catalog.json` is generated) | |

Generated folders are overwritten on every build, so changes made there are lost. If a pull request only touches generated files, we'll ask you to move the change to `hermes/` or `build.py`.

When your pull request is merged, the maintainer applies it to the source agents and runs `build.py`, so all eight platforms get the change in the next release.

## Before you start

- **Small fixes** (typos, a broken command, a clearer sentence): open a pull request directly.
- **New agents, new skills, or changes to how an agent behaves**: open an issue first using the *New agent* or *Skill improvement* template, so we can agree on the shape before you spend time on it.

## What makes a good change

**For agents**
- One clear role that doesn't overlap an existing agent. Check the [agent catalog](https://agents.pranjalsapkota.com.np/#agents) first.
- A personality that changes behaviour: principles, decision rules, what the agent refuses to do. Generic "I am helpful and thorough" text adds nothing.
- Keep the shared sections every agent has: *Token hygiene* and *Handing off*.

**For skills**
- Follow the open [`SKILL.md` format](https://agentskills.io): a `name`, a `description` that says when to use the skill, and a body of concrete steps.
- Platform-neutral wording. Say "load the `x` skill", not a tool call that only exists in one product.
- Show it working: paste a short before/after or an example run in the pull request.

**For everyone**
- No personal data: names, email addresses, phone numbers, home paths, company or client names. The build has a privacy check that fails on common patterns, but please check yourself too.
- No secrets, API keys or tokens, even fake-looking ones.
- Only contribute work you have the right to share under the MIT license. If you adapt someone else's skill, name the source and its license in the pull request, and add it to `NOTICE.md`.

## Testing your change

```bash
python3 build.py                      # regenerates every platform and runs the privacy check
claude plugin validate .              # Claude Code / Cowork marketplace (if you have Claude Code)
npx -y openclaw templates validate ./openclaw/<agent>   # an OpenClaw template (if you have Node)
```

Then try the agent on at least one platform and describe what you tested in the pull request.

## Releases

The maintainer bumps `VERSION`, adds an entry to `CHANGELOG.md`, rebuilds and tags the release (`v1.2.0`). Claude Code and Codex users get the update automatically because the version changed.

## Code of conduct

Be kind and assume good faith. Critique the work, not the person. Harassment of any kind gets you removed from the project.
