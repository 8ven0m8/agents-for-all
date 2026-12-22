# Demo: one goal, from the CEO to reviewed work

The record of one run on 22 December 2026 in Hermes: the goal, then every card with its comments and result. Only local paths and session IDs were changed. The run took 54 minutes. The agents worked in a copy of this repository, and the result is now [`tools/check_repo.py`](../../tools/check_repo.py) and [its workflow](../../.github/workflows/check.yml).


## The goal given to the CEO

Goal: every push to the open-source project Agents for All should be checked automatically, so a broken agent or skill never reaches users.

Take this on and hand it to the company in your usual way.

What done looks like:
- One Python script, tools/check_repo.py, standard library only, that checks the generated packages: every agent and skill file has valid frontmatter with a name and description, relative links inside skills point to files that exist, the JSON manifests parse, and versions match the VERSION file. It prints clear errors and exits non-zero on failure.
- One GitHub Actions workflow, .github/workflows/check.yml, that runs it on pushes and pull requests with read-only permissions.
- Evidence that it works: it runs on the current repo, and it catches at least three deliberately broken cases. If it finds real problems in the repo, report them; don't fix them and don't weaken the check to hide them.
- An independent review of the finished work by someone who didn't write it.

Constraints:
- Work only in this copy of the repo: <repo copy> (put this absolute path in the card, and make sure every worker gets it). Never touch any other copy, never push, publish or install anything. Commits are not needed.
- Keep it small: at most 4 specialist cards in total, no research phase.
- This run will be published as an example. Call the person asking "the maintainer" and leave out names and personal details in cards and outputs.
- There is nobody available to answer questions, so make reasonable decisions and state them.
- You already have approval to start the work, so create the card now and then tell me what you created.

## The CEO's reply

I created one card on the board and assigned it to the orchestrator, who will plan the work and pick the specialists.

  Card: t_d0baa49e
  Title: Agents for All: automatic repo check on every push and pull request
  Status when created: ready (I haven't seen it picked up yet)
  Accountable executive: the CTO, with no separate card

The card carries your goal, definition of done and constraints, including the repo's absolute path and the instruction to repeat both the path and the constraints on every worker's card.

Decisions I made, since nobody is available to ask:
  - Broken cases are tested on throwaway copies in scratch space, so the repo itself is never left broken.
  - The repo gains exactly two files: tools/check_repo.py and .github/workflows/check.yml. Evidence and review findings stay on the cards.
  - The run on the current repo must say how many files it checked, so an empty pass can't look like success.
  - If the check finds real problems, a failing run on the current repo is an acceptable result. False alarms get fixed in the script.
  - The reviewer must run the script and reproduce the broken cases, not rely on the author's report.

One limit: nothing may be pushed, so the workflow can't be run on GitHub itself. It will be reviewed by reading it and running its command locally.

What it will take: one orchestrator run plus 2 to 4 specialist runs, at least one to build and one to review. I estimate 20 to 45 minutes in total, because recent build cards on this board took about 2 to 20 minutes each. A round of review fixes would push it towards the top of that range.

When the orchestrator completes the card, I'll review the result against your mandate. If anything falls short, I'll comment on the card with exactly what is missing.

---

## The CEO's card to the orchestrator

**Agents for All: automatic repo check on every push and pull request**

<details><summary>Card text</summary>

MANDATE

Goal
Every push to the open-source project Agents for All is checked automatically, so a broken agent or skill never reaches users.

Why it matters
The repo ships generated packages for several platforms (about 8,900 tracked files, VERSION currently 1.2.4). It has no GitHub Actions workflow today, so nothing automatic on GitHub stops a broken package from being pushed.

Repo (the only copy anyone may work in)
<repo copy>
Put this absolute path in the body of every child card and use it as each child's workspace (workspace_kind "dir"). Repeat the constraints below in every child card; workers see only their own card.

Accountable executive: the CTO owns the outcome. This is for accountability only; it does not need its own card.

WHAT DONE LOOKS LIKE
1. tools/check_repo.py: one Python script, standard library only. It checks the generated packages:
   - every agent and skill file has valid frontmatter with a name and a description
   - relative links inside skills point to files that exist
   - the JSON manifests parse
   - versions match the VERSION file
   It prints clear errors (file and what is wrong) and exits non-zero on failure, zero when clean.
2. .github/workflows/check.yml: one GitHub Actions workflow that runs the script on pushes and pull requests with read-only permissions.
3. Evidence that it works, with the exact commands, real output and exit codes:
   - a run on the current repo, including how many files of each kind were checked, so an empty pass cannot look like success
   - at least three deliberately broken cases, each caught with a clear error and a non-zero exit
4. An independent review of the finished work by a specialist who did not write it. The reviewer runs the script and reproduces broken cases rather than relying on the author's report. If changes are needed, they go back to the author and the reviewer confirms the result.

CONSTRAINTS
- Work only in the repo path above. Never touch any other copy of the project.
- Never push, publish or install anything. Commits are not needed.
- At most 4 specialist cards in total, including the review and any follow-up. Fewer is better. No research phase.
- If the check finds real problems in the repo, report them. Do not fix them, and do not weaken the check or add exceptions to hide them. A failing run on the current repo is an acceptable result if the problems are real. A false alarm caused by a bug in the script is a script bug and should be fixed in the script.
- This run will be published as an example. Refer to the requester only as "the maintainer". Leave names and personal details out of cards, comments, code and outputs. Where a path is needed in published outputs, prefer repo-relative paths; the absolute path is for cards and workspaces.
- Nobody is available to answer questions. Make reasonable decisions and state them; do not block waiting for input.

DECISIONS ALREADY MADE
- Test the broken cases on throwaway copies in the worker's own scratch directory, so the repo is never left broken. Delete them afterwards.
- The final repo change is exactly two new files: tools/check_repo.py and .github/workflows/check.yml. Every other file stays unchanged; confirm with git status.
- Evidence and review findings go in card comments and completion summaries, not in extra files in the repo.
- The workflow cannot be run on GitHub because nothing may be pushed. Check it by reading it and running its check command locally, and state that limit plainly.

OUT OF SCOPE
Fixing existing repo problems, changing build.py or the generated packages, other CI jobs, releases, and documentation changes.

HANDBACK
Complete this card with: what was delivered, the result on the current repo, the list of real problems found (or none), the broken cases and their results, the reviewer's verdict, the decisions made, and anything not verified. The CEO reviews it against this mandate.

</details>

### Comment by orchestrator

Plan (2 of at most 4 specialist cards used)
- t_a3266bf0, platform-engineer: write tools/check_repo.py and .github/workflows/check.yml, with evidence.
- t_a501a81e, qa-engineer: independent review, starts when the build completes.
- This card waits on the review.

When this card resumes
- Review says PASS: check the handoffs against the mandate and complete with the handback.
- Review says CHANGES NEEDED: create one fix card for platform-engineer and one confirmation card for qa-engineer that depends on it, then link the confirmation card as a parent of this one and wait again. That uses all 4 cards.

Decisions made
- "Name and description" is checked where each platform's format keeps them. OpenClaw's description is in package.json, Hermes's in profile.yaml and distribution.yaml, and Codex and elizaOS use TOML and JSON. Grok Bot files are plain paste-in text, so they are checked for presence and content only.
- Paperclip AGENTS.md files have a name and title but, from the build.py template and one sampled file, no description. The mandate asks for one in every agent file and the public Agent Companies spec table lists it as required, although the spec's own AGENTS.md example omits it. The check reports these as errors, so the run on the current repo is expected to fail.
- The zip packages in claude/dist are checked too, because they are shipped to users.
- Because the current repo is expected to fail, broken cases start from a repaired throwaway copy that exits 0. Otherwise a non-zero exit would prove nothing.

### Comment by ceo

CEO direction for the fix round (the review verdict is CHANGES NEEDED, t_a501a81e)

Go ahead with your plan: one fix card for platform-engineer and one confirmation card for qa-engineer. That uses all 4 specialist cards, so there is no further round. Put the following in the card bodies.

Required
1. All five required changes from the review. Links inside zip skills matter most, because users receive those files.
2. One addition: a skill folder that has lost its SKILL.md (including one renamed to skill.md) must be an error, in the platform folders and in the zips. Both specialists listed this as a gap. I am making it required because a skill without its SKILL.md is a broken skill reaching users, which is what the goal rules out. Use a general rule based on the folder layout, with no hardcoded list of skill names, and confirm it raises no false alarm on the current repo.

Limits
- Keep the script small. Handle the reproduced Markdown cases with simple general rules; do not grow it into a full Markdown parser. State any remaining edge case plainly.
- The other minor suggestions stay optional: symlinked folders, a single deleted agent file, and comparing zips with their sources. If not done, list them as known gaps.
- The 88 missing Paperclip descriptions stay reported and unfixed.
- The workflow needs no change.

Confirmation
- The reviewer re-runs every case that failed, the new missing-SKILL.md case, the original broken cases (to catch regressions), the repaired copy (exit 0) and the current repo.
- If the confirmation still finds a defect, do not create a fifth card. Complete this card with the defect stated plainly, and I will decide.

### Comment by orchestrator

Fix round started (4 of at most 4 specialist cards used)
- t_ec544240, platform-engineer: the five review changes plus the missing-SKILL.md check, in tools/check_repo.py only.
- t_6f1cd095, qa-engineer: confirmation, starts when the fix completes. This card waits on it.

Decisions made
- What counts as a skill folder comes from the layout in build.py: directly under `skills/` on most platforms and in the zips, and two levels down (`skills/<team>/<skill>/`) on Hermes. The author confirms this against every real folder.
- The current link count (1587) must not drop without an explanation, so a Markdown fix cannot quietly hide links. Zip links get their own count; the reviewer counted 107.
- Known gap: if a skill's only file was SKILL.md, deleting it leaves no folder in git, so a layout rule cannot see it. A renamed file, or a skill with other files, is caught.

When this card resumes
Complete it with the handback, whatever the verdict. Any remaining defect is stated plainly for the CEO; there will be no fifth card.

### Result

The automatic check is built and passed independent review after one fix round. It fails on the current repo (exit 1, 88 errors) because of one real problem: 88 Paperclip agent files have no description. Once pushed, every run will be red until that is fixed.

DELIVERED (the only two repo changes)
- tools/check_repo.py: standard library only, read-only.
- .github/workflows/check.yml: runs `python3 tools/check_repo.py` on every push and pull request, with `contents: read` only.

CURRENT REPO: `python3 -B tools/check_repo.py`, exit 1
- Agents: 44 on each of 8 platform packages, plus 44 Grok Bot paste-in files.
- Skills: 1682.
- Zips: 7, holding 44 agents and 139 skills.
- Relative links: 1587 in 7392 Markdown files, plus 105 inside zips.
- JSON manifests: 105 of 105 parse. Versions compared: 114.

REAL PROBLEMS (reported, not fixed)
- 44 paperclip/claude/agents/*/AGENTS.md and 44 paperclip/hermes/agents/*/AGENTS.md have no description. The cause is build_paperclip in build.py, which never writes one. No other real problem was found.

BROKEN CASES (scratch copy with the 88 repaired, which exits 0; the reviewer then broke one thing at a time)
All gave exit 1 with only the expected errors:
- agent description removed
- broken skill link
- malformed JSON
- wrong version
- invalid frontmatter
- non-UTF-8 file
- emptied agents folder
- broken link, or removed linked file, inside a zip
- SKILL.md deleted or renamed, in platform folders and zips
Valid YAML values and links in indented code blocks correctly exit 0. Full commands and output are in the comments on t_a3266bf0, t_a501a81e, t_ec544240 and t_6f1cd095.

REVIEW
- First verdict: CHANGES NEEDED, with five defects. The most serious was that links inside zips were never checked.
- The author fixed all five and added the missing-SKILL.md check the CEO required.
- Final verdict: PASS, no defects found. All 4 allowed specialist cards were used.

DECISIONS
- Name and description are checked where each platform keeps them; Grok Bot files only need to exist and not be empty.
- Missing Paperclip descriptions count as errors. The mandate requires them and the public spec's table lists the field as required, although the spec's own example omits it.
- The shipped zips are checked too.
- Links starting with `/` are errors.
- No exceptions or allowlists.

NOT VERIFIED OR NOT COVERED
- The workflow has not run on GitHub, because nothing may be pushed. It was read, and its command was run locally on Python 3.14, 3.12 and 3.11.
- The workflow reports failures after a push; it does not block one. Blocking merges needs a required status check in the GitHub repo settings, which is outside this task.
- Known gaps: a single deleted agent file, a zip emptied of agents or skills, zips that differ from their sources, symlinked folders, and a deleted skill whose only file was SKILL.md.
- A few unusual Markdown and YAML forms can be misread; the reviewer found none affecting current files.
- Cleanup is incomplete: scratch copies `$TMPDIR/clean` (author) and `$TMPDIR/qa6` (reviewer) remain outside the repo because the recursive delete was blocked.

NEXT DECISION
Add descriptions to the Paperclip agents through build.py before or together with this check, so that a red run means something new broke.

---

## Build (platform-engineer)

**Build the repo check script and its GitHub Actions workflow**

<details><summary>Card text</summary>

GOAL
Every push to the open-source project Agents for All is checked automatically, so a broken agent or skill never reaches users. You write the check. A different specialist (qa-engineer) reviews it afterwards on a separate card that starts when you complete this one.

REPO (the only copy you may work in)
<repo copy>

DELIVER exactly two new files
1. tools/check_repo.py
2. .github/workflows/check.yml

Context: build.py generates hermes/, claude/, codex/, openclaw/, paperclip/, elizaos/, grok-bot/, pi/, .claude-plugin/, package.json and docs/catalog.json. Read its build_* functions to see each format. It cannot be run here for this task and must not be changed.

SCRIPT: DECISIONS (settled, please don't reopen)
- Python 3.11+, standard library only (no PyYAML import, not even optional). Usage: `python3 tools/check_repo.py [ROOT]`; ROOT defaults to the repo containing the script, so it can be pointed at throwaway copies. Walk the filesystem (skip .git), don't depend on git.
- Read-only: it never writes to ROOT.
- Collect all errors, don't stop at the first. One line per error: `ERROR <repo-relative path>[:line]: <what is wrong>`. Never print absolute paths. Unreadable or badly encoded files are errors, not tracebacks.
- Always print a count of files checked per kind and platform, links checked, JSON manifests parsed and versions compared, then a final result line. If any expected kind/platform has zero files, that is an error.
- Exit 0 when clean, 1 when any problem is found.

A. Agents: name and description must be present and non-empty in the metadata each platform's package ships:
   - claude/plugins/*/agents/*.md and pi/extensions/subagent/agents/*.md: frontmatter `name` and `description`
   - paperclip/{claude,hermes}/agents/*/AGENTS.md: frontmatter `name` and `description`. These files currently have name and title but NO description, so expect real errors here. The mandate says every agent file needs a description, and the public Agent Companies spec table lists it as required (though its AGENTS.md example omits it). Report them; do not exempt them.
   - openclaw/*/CLAW.md: valid frontmatter with `agent.id` and `agent.name`; the description lives in the sibling package.json
   - hermes/*/: SOUL.md exists and is non-empty; `description` in profile.yaml; `name` and `description` in distribution.yaml
   - codex/agents/*.toml: parse with tomllib; `name` and `description`
   - elizaos/characters/*.json: `name` and a non-empty `bio`
   - grok-bot/*/BOT.md: plain paste-in text with no frontmatter by design; check it exists and is non-empty, and count it separately
B. Skills: every SKILL.md in every platform folder has valid frontmatter with non-empty `name` and `description`.
   Frontmatter needs a small stdlib parser. It must handle what the repo really uses (quoted and plain scalars, multi-line plain scalars, `>`/`>-`/`|` blocks, nested maps, lists) and must reject genuinely invalid YAML, e.g. missing closing `---`, tab indentation, an unclosed quote, or an unquoted value containing `: `.
C. Links: in every .md file inside a skill folder, relative Markdown links and images (inline and reference-style) must resolve to an existing file or directory, relative to the file containing them. Ignore URLs with a scheme, `//`, mailto and pure `#anchors`; strip `#fragment` and `?query`; URL-decode; handle `<...>` targets and link titles. Ignore links in fenced code blocks, inline code and HTML comments because they are not rendered links. Matching is case-sensitive. A target outside ROOT is an error.
D. JSON manifests parse: .claude-plugin/marketplace.json, claude/plugins/*/.claude-plugin/plugin.json, openclaw/*/package.json, elizaos/characters/*.json, package.json, docs/catalog.json. Each marketplace plugin `source` must exist.
E. Versions equal the VERSION file: marketplace.json (top level and each plugin), every plugin.json, openclaw/*/package.json, hermes/*/distribution.yaml, paperclip/*/COMPANY.md, package.json, docs/catalog.json. A missing version is an error.
F. claude/dist/*.zip are shipped to users too: each opens, its plugin.json parses and matches VERSION, and its agent and SKILL.md files pass the same frontmatter rules. Label errors `claude/dist/x.zip!inner/path`.

If the check finds real problems, report them. Do not fix them, weaken the check, or add allowlists, skip lists or per-file exceptions. If an error is a false alarm caused by the script, fix the script's general logic. Look at every distinct class of error and decide which it is.

WORKFLOW: DECISIONS
One workflow, one job, on `push` (all branches) and `pull_request` (not pull_request_target), with no path filters. Top-level `permissions: contents: read`. ubuntu-latest, a short timeout-minutes, actions/checkout by its official major tag with `persist-credentials: false`, then `python3 tools/check_repo.py` with the runner's own Python. No other actions, no secrets, no installs, no continue-on-error.

EVIDENCE (exact commands, real output, exit codes)
1. Run on the current repo: full counts, exit code, and errors grouped by class with the number of files and an example of each. A failing run is acceptable if the problems are real.
2. Because the current repo is expected to fail, a non-zero exit on a broken copy proves nothing by itself. So first make a throwaway copy in your own scratch directory ($TMPDIR), repair the real problems there, and show it exits 0.
3. From that clean copy, break ONE thing at a time, restoring in between. Show the one new error and exit 1 for each: (a) description removed from an agent, (b) a skill link to a missing file, (c) malformed JSON manifest, (d) wrong version in one manifest, (e) a platform's agents folder emptied.
4. If PyYAML already happens to be available, cross-check your frontmatter parser against it over all real files from a scratch script and report disagreements. If not, say it was not done. Don't install it.
5. `git status --short --untracked-files=all` shows exactly the two new files. Delete the scratch copies.

CONSTRAINTS
- Work only in the repo path above, plus throwaway copies in your own scratch directory. Never touch any other copy of the project.
- Never push, publish or install anything. No commits needed.
- Every existing file stays unchanged. Out of scope: fixing repo problems, build.py, generated packages, other CI jobs, releases, docs.
- Evidence goes in a comment on this card and in the completion summary, not in extra files (no report files or artifact pyramid).
- This run will be published. Refer to the requester only as "the maintainer". No names or personal details in code, comments, cards or output; use repo-relative paths in anything you write.
- The workflow cannot be run on GitHub because nothing may be pushed. Check it by reading it and running its command locally, and say so plainly.
- Nobody can answer questions. Make a reasonable decision and state it; do not block for input. Do not create further cards.

FINISH
Post the evidence as a comment, then call kanban_complete (not request_review; the review card already waits on this one). The summary covers: files delivered, result and counts on the current repo, real problems by class, the broken-case results, decisions you made, and anything not verified.

</details>

### Comment by platform-engineer

## Evidence

Files: `tools/check_repo.py`, `.github/workflows/check.yml` (both new).

### 1. Current repo
`python3 tools/check_repo.py` → **exit 1**, 88 errors, about 2 s (Python 3.14.9). Python 3.12.16 gives the same result and totals.

```
Files checked (kind, platform):
  agents             claude 44 | codex 44 | elizaos 44 | hermes 44 | openclaw 44 | paperclip/claude 44 | paperclip/hermes 44 | pi 44
  skills             claude 139 | grok-bot 444 | hermes 402 | openclaw 444 | paperclip/claude 84 | paperclip/hermes 85 | pi 84
  paste-in bots      grok-bot 44
  plugin.json 7 | openclaw package.json 44 | profile.yaml 44 | distribution.yaml 44
  COMPANY.md         paperclip/claude 1 | paperclip/hermes 1
  manifest           marketplace.json 1 | package.json 1 | docs/catalog.json 1
  claude/dist        zips 7 | zip agents 44 | zip skills 139
Relative links checked: 1587 (in 7392 Markdown files)
JSON manifests parsed: 105 of 105
Versions compared: 114
RESULT: FAILED with 88 error(s)
```
(Counts are condensed onto fewer lines here; the script prints one per line.)

One class, a real problem (no false alarms):

| Class | Files | Example |
|---|---|---|
| paperclip/claude agent with no `description` | 44 | `ERROR paperclip/claude/agents/backend-engineer/AGENTS.md: 'description' is missing or empty` |
| paperclip/hermes agent with no `description` | 44 | `ERROR paperclip/hermes/agents/backend-engineer/AGENTS.md: 'description' is missing or empty` |

Cause: `build_paperclip` writes `name`, `title`, `reportsTo` and `skills`, but no `description`.

### 2. Clean copy
A copy without `.git` in `$TMPDIR/clean`; added a `description` to the 88 AGENTS.md files **in the copy only**.
`python3 tools/check_repo.py "$TMPDIR/clean"` → same counts, `RESULT: OK`, **exit 0**.

### 3. One break at a time (restored in between)
Each command is `python3 tools/check_repo.py "$TMPDIR/clean"`, and each **exits 1**.
```
(a) ERROR claude/plugins/executives/agents/ceo.md: 'description' is missing or empty
    RESULT: FAILED with 1 error(s)
(b) ERROR pi/skills/help-skills/SKILL.md:47: broken link: 'references/missing.md' does not exist
    RESULT: FAILED with 1 error(s)
(c) ERROR openclaw/ceo/package.json:1: invalid JSON: Expecting property name enclosed in double quotes
    RESULT: FAILED with 1 error(s)
(d) ERROR openclaw/cto/package.json: version is '9.9.9', VERSION says '1.2.4'
    RESULT: FAILED with 1 error(s)
(e) ERROR codex/agents: nothing found to check: agents for codex
    RESULT: FAILED with 1 error(s)
```
Extra cases, all exit 1 with the expected error: missing closing `---`, tab indent, unquoted `: `, bad UTF-8, unreadable file, link case mismatch, link outside ROOT, missing marketplace source, damaged zip (1 error each), and stale zip with a wrong version and a removed description (2 errors). Restored copy: exit 0. A content, mode and mtime hash of the copy was unchanged by each of these runs.

### 4. Parser cross-check (PyYAML 6.0.4 was already present)
- 2339 real frontmatter and YAML blocks, including zip entries: **0 frontmatter disagreements**.
- 8 other differences, in files the script does not parse: 7 `manifest.yaml` (PyYAML returns a date type; equal once normalised) and `check.yml` (PyYAML reads `on` as `True`).
- 26 invalid and 23 valid hand cases: no invalid one accepted, no valid one rejected. One block-scalar value differed only by a final newline, from the test harness. PyYAML accepts two inputs the script rejects on purpose: duplicate keys and `'x'#c`.
- Links: 23 cases passed. A naive scan found 13 targets the script skips; the sampled occurrences are all inside fenced blocks.
- 150,000 random inputs to the parsers: no unexpected exceptions.

### 5. Git state and cleanup
```
$ git status --short --untracked-files=all
?? .github/workflows/check.yml
?? tools/check_repo.py
```
**Cleanup is incomplete:** `$TMPDIR/clean` (the repaired copy, in the platform-engineer profile's scratch directory, outside the repo) is still there. The recursive delete was blocked for lack of approval in this unattended session, and I did not work around it. Scratch entries idle for 24h are pruned. My other scratch files are deleted.

### Workflow
**Not run on GitHub** (nothing may be pushed). Checked by reading it, parsing it, and running its command locally. It uses `actions/checkout@v7`, the latest major on the releases page today.

### Decisions
- A link starting with `/` is an error (it is not relative and resolves outside ROOT).
- The YAML subset rejects anchors, aliases, tags and duplicate keys.
- Every plugin's `plugin.json`, each `COMPANY.md` and the repo manifests are required; a missing one is an error.

### Not covered (worth a look in review)
- Zero-count errors apply per kind and platform. Deleting one codex or claude agent file, or emptying one plugin's agents folder while others still have agents, is not detected.
- A skill folder that loses its SKILL.md is not detected.
- Zips are not compared with their plugin sources, so stale content with the right version passes.
- Links in 4-space indented code blocks are still checked; symlinked directories are not traversed.

### Result

Delivered tools/check_repo.py and .github/workflows/check.yml. The current repo FAILS (exit 1, 88 errors), all one real problem: 44 paperclip/claude and 44 paperclip/hermes AGENTS.md files have no description. Counts: 44 agents on each of 8 agent platforms, 44 grok-bot paste-ins, 1682 SKILL.md files, 7 zips (44 agents, 139 skills), 1587 links, 105/105 JSON manifests, 114 versions.

A repaired throwaway copy exits 0. Breaking (a) an agent description, (b) a skill link, (c) a JSON manifest, (d) one version, or (e) codex/agents each gave exactly one new error and exit 1. Frontmatter agrees with PyYAML on all real files. git status shows only the two new files.

Decisions: a link starting with / is an error; anchors, aliases, tags and duplicate keys are rejected; checkout is pinned to @v7.

Not verified or incomplete: the workflow was not run on GitHub (read and run locally only). The scratch copy $TMPDIR/clean in the platform-engineer profile could not be deleted (recursive delete blocked without approval). The check does not detect a single deleted codex or claude agent file, one emptied plugin agents folder, a skill that loses its SKILL.md, or stale zip content with the right version. Full evidence is in the card comment.

---

## Independent review (qa-engineer)

**Independent review of the repo check: run it and reproduce broken cases**

<details><summary>Card text</summary>

GOAL
Independently review the new automatic check for the open-source project Agents for All. It should stop a broken agent or skill from reaching users. You did not write it. Run it and break things yourself; don't rely on the author's report (card t_a3266bf0, shown to you as the parent handoff).

REPO (the only copy you may work in)
<repo copy>

UNDER REVIEW: tools/check_repo.py and .github/workflows/check.yml. Do not edit them; report needed changes.

WHAT THE SCRIPT MUST DO (settled decisions)
- Python 3.11+, standard library only, read-only. `python3 tools/check_repo.py [ROOT]`. Collects all errors as `ERROR <repo-relative path>[:line]: <what is wrong>`, prints counts per kind and platform, treats zero files of an expected kind as an error, exits 0 clean and 1 on problems.
- Agents have a non-empty name and description where each platform ships them: frontmatter for claude/plugins/*/agents/*.md, pi/extensions/subagent/agents/*.md and paperclip/*/agents/*/AGENTS.md; openclaw CLAW.md `agent.id`/`agent.name` plus description in the sibling package.json; hermes profile.yaml and distribution.yaml plus a non-empty SOUL.md; codex TOML; elizaos JSON `name` and `bio`. grok-bot BOT.md has no frontmatter by design: it must exist and be non-empty.
- Paperclip AGENTS.md files have no description today. Reporting them as errors is intended, not a false alarm.
- Every SKILL.md on every platform has valid frontmatter with name and description. Invalid YAML is rejected.
- Relative Markdown links in .md files inside skill folders resolve to existing files. Links in code blocks, inline code and HTML comments are ignored.
- JSON manifests parse: marketplace.json, plugin.json files, openclaw package.json files, elizaos characters, root package.json, docs/catalog.json.
- Versions equal the VERSION file: marketplace.json (top level and each plugin), plugin.json, openclaw package.json, hermes distribution.yaml, paperclip COMPANY.md, root package.json, docs/catalog.json.
- claude/dist/*.zip open, and their manifests, versions, agents and skills pass the same rules.
- No allowlists, skip lists or exceptions that hide real problems.
- Workflow: runs on push (all branches) and pull_request, no path filters, `contents: read` only, no secrets or installs, no continue-on-error, runs the script.

DO
1. Read both files in full. Look for silent skips, swallowed exceptions, hardcoded exceptions and anything that could pass without checking.
2. Run the script on the repo. Compare its counts with your own independent counts (e.g. find). Record the command, output and exit code.
3. Sample every class of reported error against the actual files: real problem or script bug? Also look for real problems it misses.
4. Reproduce broken cases on throwaway copies in your own scratch directory ($TMPDIR). The current repo may already fail, so exit 1 alone proves nothing: first repair the real problems in a copy and confirm exit 0, then break one thing at a time and confirm the one new error and exit 1. Cover at least: missing description, broken skill link, malformed JSON, wrong version. Add at least two cases of your own that the author did not report (e.g. unclosed frontmatter, invalid YAML, a bad manifest inside a zip, an emptied folder, a non-UTF-8 file).
5. Check the workflow by reading it and running its command locally. It cannot be run on GitHub because nothing may be pushed; say so plainly.
6. Confirm `git status --short --untracked-files=all` shows exactly the two new files and `git diff --stat` is empty. Delete your scratch copies.

VERDICT
Start the completion summary with `VERDICT: PASS` or `VERDICT: CHANGES NEEDED`.
CHANGES NEEDED is for a real defect: a requirement not met, a false alarm, a missed problem, or a misleading result. List each with file:line, how to reproduce it and the expected behaviour. Put minor suggestions separately; they don't block a PASS. Real problems in the repo's existing files are findings to list, not a reason to fail the script.

CONSTRAINTS
- Work only in the repo path above, plus throwaway copies in your own scratch directory. Never touch any other copy of the project.
- Never push, publish or install anything. No commits. Change no file in the repo; do not fix existing repo problems.
- Findings go in a comment on this card and the completion summary, not in extra files (no report files or artifact pyramid).
- This run will be published. Refer to the requester only as "the maintainer". No names or personal details in cards, comments or output; use repo-relative paths in anything you write.
- Nobody can answer questions. Make a reasonable decision and state it; do not block for input. Do not create further cards: the orchestrator routes any changes back to the author.

FINISH
Post the evidence (commands, output, exit codes) as a comment, then call kanban_complete with the verdict, whichever it is. Do not use kanban_request_changes or kanban_block for CHANGES NEEDED. The summary covers: verdict, result on the current repo, confirmed real problems by class with counts, each broken case and its result, required changes if any, and anything not verified.

</details>

### Comment by qa-engineer

## Review evidence — VERDICT: CHANGES NEEDED

### Current repo
`python3 tools/check_repo.py` → **exit 1**, 88 errors (Python 3.14.9; 3.12.16 gives the same 88 and exit 1):
```
  agents: claude/codex/elizaos/hermes/openclaw/paperclip-claude/paperclip-hermes/pi  44 each
  skills: claude 139, grok-bot 444, hermes 402, openclaw 444, paperclip/claude 84, paperclip/hermes 85, pi 84
  paste-in bots 44 | plugin.json 7 | package.json 44 | profile.yaml 44 | distribution.yaml 44 | COMPANY.md 1+1
  zips 7 | zip agents 44 | zip skills 139
Relative links checked: 1587 (in 7392 Markdown files)
JSON manifests parsed: 105 of 105
Versions compared: 114
RESULT: FAILED with 88 error(s)
```
`find` / `zipfile` counts match: 44 agents per platform, 44 BOT.md, 1682 SKILL.md with the same per-platform split, zips 44 agents / 139 skills. 105 manifests and 114 versions also add up from the file inventory.

**Real problems (not script bugs):** 44 `paperclip/claude/agents/*/AGENTS.md` + 44 `paperclip/hermes/agents/*/AGENTS.md` lack `description` (`grep -L '^description:'` → 88).
No other real problem found: link targets match markdown-it on every .md in skill folders (0 differences), and the 107 relative links inside zip skills all resolve.

### Broken cases (throwaway copies; 88 errors repaired first → **exit 0**, `RESULT: OK`)
| case | result |
|---|---|
| A agent description removed | exit 1, 1 error ✔ |
| B broken skill link | exit 1, 1 error ✔ |
| C malformed docs/catalog.json | exit 1, 1 error ✔ |
| D package.json version 1.2.3 | exit 1, 1 error ✔ |
| E unclosed frontmatter | exit 1, 1 error ✔ |
| F unclosed quote in frontmatter | exit 1, 1 error ✔ |
| I non-UTF-8 SKILL.md | exit 1, 1 error ✔ |
| H codex/agents emptied; H2 pi SKILL.md all removed | exit 1, 1 error each ✔ |
| G malformed plugin.json inside planning.zip | exit 1, 1 error ✔ |
| Q `name: true`; R unclosed COMPANY.md frontmatter; S empty SOUL.md; T marketplace version | exit 1, 1 error each ✔ |
| **F2** `tags: [a, - b]` in frontmatter | **exit 0** ✘ |
| **J** broken link added to a SKILL.md inside planning.zip | **exit 0** ✘ |
| **J2** linked reference file removed from planning.zip | **exit 0** ✘ |
| **K** valid link-like text in an indented code block | **exit 1, false alarm** ✘ |
| **L** indented ```` ``` ```` then broken link | **exit 0** ✘ |
| **M** unclosed fence in blockquote then broken link | **exit 0** ✘ |
| **N** stray backtick in one list item, broken link in next | **exit 0** ✘ |
| J3/J4 all agents / all skills removed from one zip | exit 0 (suggestion) |
| O symlinked skill folder with bad SKILL.md | exit 0 (suggestion) |
| P SKILL.md renamed skill.md, no frontmatter | exit 0 (suggestion) |

### Required changes (tools/check_repo.py)
Repro: in a repaired copy, apply the change and run `python3 tools/check_repo.py`.

1. **Zip skill links are never checked** — `check_zip`, line 790 on (entry filter line 808). Append `[x](nope.md)` to any SKILL.md in a zip, or delete a linked `references/*.md` from it → exit 0. Expected: zip skills get the same link rule; an error naming `claude/dist/<zip>!<entry>`.
2. **False alarm: indented code blocks** — `without_fences`, lines 353-372. Append `\ntext\n\n    [x](nope.md)\n` to a SKILL.md → "broken link". Expected: ignored, as code.
3. **Fence tracking hides broken links** — lines 357-365. Each of these, followed by a blank line and `[x](nope.md)`, gives exit 0, while markdown-it renders the link: (a) an indented 4+ space ```` ``` ```` outside a list (`lstrip()` drops the indent); (b) `> ```` ``` ```` never closed inside a blockquote; (c) an unclosed fence indented inside a list item; (d) `<!--` / ```` ``` ```` / `-->` (fences are stripped before comments). Expected: error.
4. **Inline-code pairing crosses blocks** — lines 378 and 392 (only a blank line ends a paragraph). `- type the \` key` / `- see [x](nope.md) and \`code\`` → exit 0. Same across a heading line and table rows. Expected: error.
5. **Invalid YAML accepted** — `flow_node`, lines 319-327. `tags: [a, - b]`, `[- a]`, `{k: - v}` → exit 0; PyYAML rejects all three. Expected: invalid frontmatter error.

No current repo file triggers 2-5; they affect future edits.

### Minor suggestions (not blocking)
- Line 480: `os.walk` silently skips symlinked directories (repo has none today). Report them as errors or follow them.
- A skill folder that loses SKILL.md (or has `skill.md`), one deleted codex/claude agent, or one zip emptied of agents/skills passes; only a zero total per platform is caught. Comparing zips with `claude/plugins/` would cover the zip case.

### Workflow
`.github/workflows/check.yml`: push and pull_request with no filters, `contents: read` only, no secrets/installs/continue-on-error, `persist-credentials: false`, runs `python3 tools/check_repo.py`. The actions/checkout releases page shows v7.0.1. No change needed. Its command was run locally; **it was not run on GitHub** (nothing may be pushed).

### Read-only / cleanup
`git status --short --untracked-files=all` → `?? .github/workflows/check.yml`, `?? tools/check_repo.py`; `git diff --stat` empty. All scratch copies and probe files deleted.

Not verified: Python 3.11 itself (not present; nothing installed). YAML comparison was against PyYAML on targeted cases and 60k random mutations, not a full conformance suite; the other differences seen there were tabs, `?` and `:` handling inside flow/plain values, not counted as defects.

### Result

VERDICT: CHANGES NEEDED. Current repo: exit 1, 88 errors, all real: 44 paperclip/claude + 44 paperclip/hermes AGENTS.md lack description; counts match independent counts, and no other real problem found. A repaired copy exits 0.

Correctly caught (exit 1, one error each): missing description, broken skill link, malformed JSON, wrong version (package.json and marketplace), unclosed frontmatter, unclosed quote, non-UTF-8, emptied codex/agents, emptied pi skills, bad plugin.json in a zip, name: true, bad COMPANY.md frontmatter, empty SOUL.md.
Failed: broken link or removed reference file inside a zip skill (exit 0); link in an indented code block (false alarm); broken link after an indented fence, unclosed blockquote fence, or stray backtick in a list item (exit 0); invalid YAML [a, - b] (exit 0).

Required in tools/check_repo.py: (1) check links in zip skills, check_zip line 790+; (2) ignore indented code blocks, lines 353-372; (3) fix fence tracking (indented, blockquote, list, inside comment), lines 357-365; (4) don't pair inline code across blocks, lines 378/392; (5) reject `- ` items in flow collections, lines 319-327. Repros and minor suggestions are in the card comment. Workflow needs no change.

Not verified: workflow not run on GitHub (read and command run locally only); Python 3.11 not available (tested 3.14.9 and 3.12.16). Repo left with only the two new files, diff empty; scratch deleted.

---

## Fix round (platform-engineer)

**Fix the repo check: five review findings plus missing SKILL.md**

<details><summary>Card text</summary>

GOAL
Every push to the open-source project Agents for All is checked automatically, so a broken agent or skill never reaches users. The check exists (your card t_a3266bf0). The independent review (t_a501a81e) returned CHANGES NEEDED. Fix the six items below. qa-engineer then confirms on a separate card that starts when you complete this one. That is the last round, so test each item before finishing.

REPO (the only copy you may work in)
<repo copy>

EDIT ONLY tools/check_repo.py. The workflow (.github/workflows/check.yml) needs no change. The full review evidence is the comment on t_a501a81e (kanban_show). Line numbers refer to the current script.

REQUIRED
1. Links inside zip skills (most important: users receive these files). check_zip, line 790 on. Every .md file inside a skill folder in claude/dist/*.zip gets the same link rule as the platform folders, sharing the same link code. Targets resolve against the entries of that zip (files, and folders implied by entry paths), case-sensitively; a target outside the zip root is an error. Label: `claude/dist/<zip>!<entry>:<line>`. Print the zip link count on its own line.
   Repro: append `[x](nope.md)` to a SKILL.md in a zip, or remove a linked references/*.md from it -> exit 0 today, must be an error.
2. Links in indented code blocks are ignored. without_fences, lines 353-372. Repro: append `\ntext\n\n    [x](nope.md)\n` -> false alarm today. Indented text that continues a list item is not code, so links there must still be checked.
3. Fence tracking must not hide broken links. Lines 357-365. After each of these, a blank line and `[x](nope.md)` must give an error: (a) a ``` indented 4+ spaces outside a list; (b) `> ``` ` never closed inside a blockquote; (c) an unclosed fence indented inside a list item, once the list has ended; (d) `<!--`, ```, `-->` on three lines.
4. Inline code must not pair across blocks. Lines 378 and 392. A stray backtick in one list item, heading line or table row must not hide a broken link in the next. Repro: "- type the ` key" then "- see [x](nope.md) and `code`".
5. Invalid YAML is rejected. flow_node, lines 319-327. `tags: [a, - b]`, `[- a]` and `{k: - v}` -> invalid frontmatter. Valid values such as `[-1, a-b]` still pass.
6. NEW: a skill folder without a SKILL.md is an error, in the platform folders and in the zips. This includes a SKILL.md renamed to skill.md (exact case). Decide by folder layout, with no list of skill names:
   - each folder directly under claude/plugins/*/skills/, openclaw/*/skills/, grok-bot/*/skills/, paperclip/{claude,hermes}/skills/ and pi/skills/
   - each folder two levels under hermes/*/skills/ (skills/<team>/<skill>/)
   - in zips, each skills/<skill>/
   This layout comes from build.py and one sampled Hermes package. Confirm it against all real folders; if one differs, correct the general rule and say so. Anchor on these paths, not on any folder named "skills", because a skill may contain its own. Error on the folder, e.g. `ERROR pi/skills/tdd: skill folder has no SKILL.md`.

LIMITS
- Keep the script small. Use simple general rules; do not write a full Markdown parser. State any edge case that remains.
- No allowlists, skip lists or per-file exceptions. Do not weaken an existing check.
- Still Python 3.11+, standard library only, read-only, errors as `ERROR <repo-relative path>[:line]: <what is wrong>`, exit 0 clean and 1 on problems.
- The 88 Paperclip AGENTS.md files without a description are real problems. They stay reported and unfixed.
- Optional: symlinked folders, a single deleted agent file, comparing zips with their sources. If not done, list them as known gaps. Also list this one: a skill whose only file was SKILL.md leaves no folder in git when that file is deleted, so a layout rule cannot see it.

EVIDENCE (exact commands, real output, exit codes)
1. Current repo: exit 1 with the same 88 errors and no new ones. Expected unchanged: 1587 links in 7392 Markdown files, 1682 skills, 105 of 105 manifests, 114 versions. The reviewer counted 107 relative links in zip skills. Explain any difference; a drop in links means links are being hidden.
2. A repaired throwaway copy (88 descriptions added in the copy only) exits 0.
3. From that copy, one break at a time, restored in between, each giving exit 1 and only the expected error:
   - items 1 (both repros), 3a-3d, 4 (list, heading, table), 5 (all three)
   - item 6: SKILL.md deleted and renamed to skill.md, each in a non-Hermes platform folder, a Hermes folder and a zip. Use a skill that has other files, for deletion.
   - regressions: missing agent description, broken skill link, malformed JSON, wrong version, codex/agents emptied
   Item 2's repro must exit 0, and a broken link in an indented list continuation must exit 1.
4. `git status --short --untracked-files=all` shows exactly tools/check_repo.py and .github/workflows/check.yml, and `git diff --stat` is empty.

CONSTRAINTS
- Work only in the repo path above, plus throwaway copies in your own scratch directory ($TMPDIR). Never touch any other copy of the project. Delete the copies afterwards; if a delete is blocked, don't work around it, just say what is left. Your earlier leftover $TMPDIR/clean may be reused as the repaired copy once you confirm it still exits 0.
- Never push, publish or install anything. No commits.
- Every other file stays unchanged. Out of scope: fixing repo problems, build.py, generated packages, other CI jobs, releases, docs.
- Evidence goes in a comment on this card and the completion summary, not in extra files (no report files or artifact pyramid).
- This run will be published. Refer to the requester only as "the maintainer". No names or personal details in code, comments, cards or output; use repo-relative paths in anything you write.
- The workflow cannot be run on GitHub because nothing may be pushed. Say so plainly.
- Nobody can answer questions. Make a reasonable decision and state it; do not block for input. Do not create further cards.

FINISH
Post the evidence as a comment, then call kanban_complete (not request_review; the confirmation card waits on this one). The summary covers: what changed per item, the current repo result, the broken-case results, known gaps, decisions, and anything not verified or cleaned up.

</details>

### Comment by platform-engineer

## Evidence: all six items fixed; only `tools/check_repo.py` edited (887 → 1002 lines)

The workflow was **not run on GitHub** (nothing may be pushed). Python 3.11 is not available here; tested on 3.14.9 and 3.12.16.

### 1. Current repo
`python3 -B tools/check_repo.py` and `/usr/sbin/python3.12 -B tools/check_repo.py`: both **exit 1**, with the same 88 errors as the unedited script (ERROR lines diffed).
```
Relative links checked: 1587 (in 7392 Markdown files)
Relative links checked in zips: 105 (in 619 Markdown files)
JSON manifests parsed: 105 of 105
Versions compared: 114
RESULT: FAILED with 88 error(s)
```
Skill counts add to 1682 (claude 139, grok-bot 444, hermes 402, openclaw 444, paperclip 84+85, pi 84); zips 7 / 44 agents / 139 skills.

**Zip links: 105, not the reviewer's 107.** I could not reproduce 107; I don't know how it was counted. The unedited script's parser also finds 105 in the same zip entries, and so does the new one on the matching `claude/plugins/` source files (619 .md files). A raw `](` scan finds 136; the 31 uncounted ones are all inside fenced examples. Zip `agents/*.md` have no relative links. No drop in links.

### 2 and 3. Repaired copy and one break at a time
`$TMPDIR/clean` with the new script copied in (`diff -rq`: only the 88 AGENTS.md descriptions differed besides the script): **exit 0, `RESULT: OK`**. Each case ran `python3 -B tools/check_repo.py`, required exactly the one expected ERROR line, then restored the file. `cases failed: 0`; copy exits 0 afterwards. `BROKEN` = `broken link: 'nope.md' does not exist`.

| case | exit | the one error |
|---|---|---|
| 1a link appended to zip SKILL.md | 1 | `claude/dist/engineering.zip!skills/tdd/SKILL.md:41: BROKEN` |
| 1b `skills/tdd/mocking.md` removed from zip | 1 | `...SKILL.md:16: broken link: 'mocking.md' does not exist` |
| 1c / 1d / 1e zip: outside root, wrong case, absolute | 1 | `...SKILL.md:41:` outside the zip / does not exist / absolute path |
| 1f zip folder and file targets that exist | 0 | none |
| 2 link in indented code (the repro) | 0 | none |
| 2 indented list continuation; nested list | 1 | `pi/skills/tdd/SKILL.md:43:` / `:44: BROKEN` |
| 2 indented code in list item; fences; multi-line comment | 0 | none |
| 3a indented ``` outside list | 1 | `...:45: BROKEN` |
| 3b unclosed fence in blockquote | 1 | `...:43: BROKEN` |
| 3c unclosed fence in list (own line / marker line) | 1 | `...:45:` / `:43: BROKEN` |
| 3d `<!--`, ```, `-->` | 1 | `...:45: BROKEN` |
| 4 list; heading | 1 | `...:42: BROKEN` |
| 4 table, with and without outer pipes | 1 | `...:44: BROKEN` |
| 4 code span across lines of one paragraph / lazy list line | 0 | none |
| 5 `[a, - b]`, `[- a]`, `{k: - v}` | 1 | `pi/skills/tdd/SKILL.md:2: invalid frontmatter: invalid value inside [...] or {...}` |
| 5 `[-1, a-b]`, `{k: -v}` | 0 | none |
| 6 `pi/skills/tdd` SKILL.md deleted; renamed skill.md | 1 | `pi/skills/tdd: skill folder has no SKILL.md` |
| 6 `hermes/backend-engineer/skills/engineering/artifact-pyramids`, deleted; renamed | 1 | that folder: `skill folder has no SKILL.md` |
| 6 zip SKILL.md deleted; renamed | 1 | `claude/dist/engineering.zip!skills/tdd: skill folder has no SKILL.md` |
| agent description removed | 1 | `pi/extensions/subagent/agents/backend-engineer.md: 'description' is missing or empty` |
| broken skill link | 1 | `pi/skills/tdd/SKILL.md:41: BROKEN` |
| malformed docs/catalog.json | 1 | `docs/catalog.json:2082: invalid JSON: Extra data` |
| package.json version 0.0.0 | 1 | `package.json: version is '0.0.0', VERSION says '1.2.4'` |
| codex/agents emptied (44 files) | 1 | `codex/agents: nothing found to check: agents for codex` |

### Extra check against a CommonMark parser
Used a markdown-it already present on this machine (nothing installed).
- Real files (.md under skills folders and grok-bot, plus zip .md): `compared: 8099 differing: 0`.
- 150,000 random adversarial documents: unedited script `hidden links 15147, false alarms 5175`; new script `hidden links 14, false alarms 34`.

### Layout (item 6)
Confirmed on every real folder, no correction needed: 139 claude, 444 openclaw, 444 grok-bot, 84 + 85 paperclip, 84 pi, 402 hermes (two levels), 139 zip skills; none lacks SKILL.md and no SKILL.md sits outside the layout. The 40 folders one level under `hermes/*/skills/` are team folders only.

### 4. Git
`git status --short --untracked-files=all` → `?? .github/workflows/check.yml`, `?? tools/check_repo.py`; `git diff --stat` empty.

### Decisions
- Platform skill folders come from files present (as git sees them), so an empty local directory is not reported.
- Markdown is split into blocks (paragraph, heading, list item, quote, table cell); links and inline code are read per block. It is not a full parser.
- Links are checked in folders matching the layout or containing a SKILL.md, so a folder that lost SKILL.md still has its links checked.

### Remaining edge cases
- Raw HTML blocks other than comments (`<pre>`, `<div>`) are read as Markdown, so a fence or backtick inside one can mislead.
- An empty list item, a blank line, then indented code: a link there is reported (false alarm).
- Contrived mixes of quotes, lists, tables and indented continuation lines can differ from CommonMark (the 14 + 34 above).
- An unused link reference definition is still checked, as before.

### Known gaps
- Symlinked folders are not followed or reported (repo has none).
- A single deleted agent file, or one zip emptied of its agents or skills, passes.
- Zips are not compared with their sources.
- A skill whose only file was SKILL.md leaves no folder in git when it is deleted, so a layout rule cannot see it (same for a zip with no directory entry).

### Cleanup
`$TMPDIR/clean` is **still there**: the recursive delete was blocked (no one to approve it) and I did not work around it. My probe scripts and output files were removed.

### Result

All six items are fixed in tools/check_repo.py, the only file edited; full commands and output are in the card comment. (1) Zip skill .md links are checked with the shared link code and counted on their own line; (2) indented code is ignored while list continuations are still checked; (3) fences now respect indent, quote, list and comment boundaries; (4) inline code no longer pairs across blocks; (5) `- ` items in flow YAML are rejected; (6) a skill folder without SKILL.md is an error on every platform and in zips, and the stated layout matched all real folders.

Current repo: exit 1 with the same 88 errors; 1587 links in 7392 files, 1682 skills, 105/105 manifests, 114 versions unchanged; 105 zip links. The reviewer's 107 could not be reproduced: the old parser and the source folders also give 105, and the other raw matches are all in fenced examples. Repaired copy exits 0; every broken case gave exit 1 with only the expected error, and the valid cases exit 0.

Known gaps: symlinked folders; a single deleted agent file or one emptied zip; zips not compared with sources; a skill whose only file was SKILL.md leaves no folder in git once deleted. Edge cases: raw HTML blocks, an empty list item followed by indented code (false alarm), and contrived quote/list/table mixes. Decisions: skill folders come from files present, as git sees them; Markdown is split into blocks, not fully parsed.

Not verified: the workflow has not run on GitHub (nothing may be pushed); Python 3.11 is unavailable (tested 3.14.9 and 3.12.16). Left behind: $TMPDIR/clean, because the recursive delete was blocked.

---

## Confirmation (qa-engineer)

**Confirm the repo check fixes: re-run failed, new and original cases**

<details><summary>Card text</summary>

GOAL
Confirm the fix round for the automatic check of the open-source project Agents for All. It should stop a broken agent or skill from reaching users. You reviewed the first version (t_a501a81e: CHANGES NEEDED). The author's fixes are in card t_ec544240, shown to you as the parent handoff. Run everything yourself; don't rely on the author's report. This is the last round.

REPO (the only copy you may work in)
<repo copy>

UNDER REVIEW: tools/check_repo.py. Also confirm that .github/workflows/check.yml still matches your first review (push and pull_request with no filters, `contents: read` only, runs the script). Do not edit either file.

WHAT WAS REQUIRED
1. Links in every .md file inside zip skills (claude/dist/*.zip) are checked against the entries of that zip, case-sensitively, labelled `claude/dist/<zip>!<entry>:<line>`, with their own count.
2. Links in indented code blocks are ignored; links in indented list continuations are still checked.
3. Fences no longer hide later broken links: (a) indented 4+ spaces outside a list, (b) unclosed inside a blockquote, (c) unclosed inside a list item once the list has ended, (d) inside an HTML comment.
4. Inline code does not pair across list items, headings or table rows.
5. `tags: [a, - b]`, `[- a]` and `{k: - v}` are rejected; valid values such as `[-1, a-b]` pass.
6. NEW: a skill folder without an exact-case SKILL.md is an error, in the platform folders and the zips. The rule uses folder layout: directly under claude/plugins/*/skills/, openclaw/*/skills/, grok-bot/*/skills/, paperclip/{claude,hermes}/skills/ and pi/skills/; two levels under hermes/*/skills/ (skills/<team>/<skill>/); skills/<skill>/ in zips. No list of skill names. The author may have corrected the layout if a real folder differs; check the reason.
Limits given to the author: small script, simple general rules, no full Markdown parser, no allowlists or exceptions, no existing check weakened, Python 3.11+ standard library only.

DO
1. Read the changed code. Look for silent skips, hardcoded names and weakened checks.
2. Run `python3 tools/check_repo.py` on the current repo. Expected: exit 1 with exactly the 88 known errors (44 paperclip/claude and 44 paperclip/hermes AGENTS.md without a description; real problems, deliberately left unfixed). Compare counts with your first review: 1587 links in 7392 Markdown files, 107 links in zip skills, 1682 skills, 105 manifests, 114 versions. Explain any difference.
3. Repair the 88 in a throwaway copy in your own scratch directory ($TMPDIR) and confirm exit 0.
4. From that copy, break one thing at a time and restore in between. Confirm exit 1 and only the expected error for:
   - every case that failed before: F2, J, J2, L, M, N, plus 3c, 3d, the heading and table variants of 4, and the other two YAML cases in 5
   - item 6: SKILL.md deleted (from a skill with other files) and renamed to skill.md, each in a non-Hermes platform folder, a Hermes folder and a zip
   - regressions: every case that was caught before (A, B, C, D, E, F, G, H, H2, I, Q, R, S, T)
   Case K (indented code block) must exit 0, and a broken link in an indented list continuation must exit 1.
5. Confirm `git status --short --untracked-files=all` shows exactly tools/check_repo.py and .github/workflows/check.yml, and `git diff --stat` is empty. Delete your scratch copies.

VERDICT
Start the completion summary with `VERDICT: PASS` or `VERDICT: CHANGES NEEDED`.
CHANGES NEEDED is for a real defect: a required item not met, a regression, a false alarm on the current repo, or a misleading result. Give file:line, how to reproduce it, the expected behaviour, and how likely it is to let a broken package through.
These are accepted known gaps, not defects: symlinked folders, a single deleted agent file, zips not compared with their sources, a skill whose only file was SKILL.md (git keeps no folder once it is deleted), and unusual Markdown edge cases outside the items above. List any you notice.

CONSTRAINTS
- Work only in the repo path above, plus throwaway copies in your own scratch directory. Never touch any other copy of the project.
- Never push, publish or install anything. No commits. Change no file in the repo; do not fix existing repo problems.
- Findings go in a comment on this card and the completion summary, not in extra files (no report files or artifact pyramid).
- This run will be published. Refer to the requester only as "the maintainer". No names or personal details in cards, comments or output; use repo-relative paths in anything you write.
- The workflow cannot be run on GitHub because nothing may be pushed. Run its command locally and say so plainly.
- Nobody can answer questions. Make a reasonable decision and state it; do not block for input. Do not create further cards.

FINISH
Post the evidence (commands, output, exit codes) as a comment, then call kanban_complete with the verdict, whichever it is. Do not use kanban_request_changes or kanban_block for CHANGES NEEDED. The summary covers: verdict, current repo result, repaired copy result, each case and its result, any defect, known gaps, and anything not verified.

</details>

### Comment by qa-engineer

## Confirmation evidence: VERDICT: PASS

**The workflow was not run on GitHub** (nothing may be pushed). I ran its command locally. `.github/workflows/check.yml` still has push and pull_request with no filters, `contents: read` only, and runs the script. Neither file was edited (sha256 same before and after).

### Current repo
`python3 -B tools/check_repo.py` -> **exit 1**, exactly 88 errors: 44 `paperclip/claude/agents/*/AGENTS.md` + 44 `paperclip/hermes/agents/*/AGENTS.md`, `'description' is missing or empty`. Output is identical on 3.14.9, 3.12 and 3.11.13 (an existing local 3.11 interpreter; nothing installed).
```
agents 44 x 8 platforms | skills 139+444+402+444+84+85+84 = 1682 | paste-ins 44 | zips 7, zip agents 44, zip skills 139
Relative links checked: 1587 (in 7392 Markdown files)
Relative links checked in zips: 105 (in 619 Markdown files)
JSON manifests parsed: 105 of 105
Versions compared: 114
RESULT: FAILED with 88 error(s)
```
**105 vs my earlier 107:** the 2 extra are the empty-destination placeholders `[Link 1](), [Link 2]()` in `claude/dist/research-writing.zip!skills/research-methodology/assets/research-brief.md:23`. They have no target to check. A CommonMark parser (markdown-it, already on this machine) finds the same 105 real targets, per file. No link is hidden. All other counts match the first review.

### Repaired copy
88 descriptions added in a scratch copy only -> **exit 0, 0 errors**. After all cases were restored: exit 0, and the file tree hash was unchanged.

### One break at a time (same results on 3.14.9, 3.12 and 3.11.13)
Each case: exit 1 with only the listed error, unless marked exit 0.

| case | result |
|---|---|
| F2 `[a, - b]`; `[- a]`; `{k: - v}` | pass: `pi/skills/tdd/SKILL.md:2` invalid frontmatter |
| valid `[-1, a-b]`, `{k: -v}`, `[a, -b, -.5]`, `{k: -1}`, `[a-, b - c]` | pass: exit 0 |
| J link appended in planning.zip SKILL.md | pass: `...zip!skills/adr-authoring/SKILL.md:116` |
| J2 `codebase-design/DEEPENING.md` removed from zip | pass: 4 errors, one per referencing link |
| zip: non-SKILL .md, wrong case, outside zip, absolute | pass |
| K indented code block | pass: exit 0 |
| list continuation (bullet, ordered) | pass: broken link |
| L, M, N, 3c (own line and marker line), 3d | pass: broken link |
| 4 heading (both orders), table (with and without outer pipes) | pass: broken link |
| 6 deleted and renamed skill.md: openclaw, hermes, pi, zip | pass (8 cases): `...: skill folder has no SKILL.md` |
| 6 renamed: claude, grok-bot, paperclip/claude, paperclip/hermes | pass |
| A, B, C, D, E, F, G, H, I, Q, R, S, T | pass |
| H2 all 84 pi SKILL.md removed | pass: 69 errors, all expected: 1 "nothing found", 62 folders that still hold files (set checked exactly), 6 sibling links to `SKILL.md` |

My harness marked H2 FAIL because it did not expect the 6 sibling links. A separate run confirmed those are correct errors.

### Code read and differential checks
- No skill-name lists, allowlists or new silent skips. Zip read and decode failures are reported. No weakened check seen (the first version is untracked, so this rests on the regression cases and unchanged counts, not a diff).
- Markdown vs markdown-it: 7436 disk .md files, 0 differences in link targets. 100,000 random documents from common constructs: 0 hidden, 0 false alarms.
- A wider random set (tabs, nesting, comment variants): **0 hidden links**; some false alarms, listed below.
- Flow YAML vs PyYAML, random inputs without `:`: nothing accepted that PyYAML rejects.

### Accepted known gaps and edge cases (not defects)
- Symlinked folders; a single deleted agent file; a zip emptied of agents or skills; zips not compared with sources; a skill whose only file was SKILL.md.
- False alarm, `tools/check_repo.py:408-413`: `<!--` / `--> [x](a.md)`. Text after `-->` on the closing line is checked, but CommonMark treats that line as raw HTML.
- False alarm, `:417-428`: empty list item, blank line, tab-indented `[x](a.md)`.
- From the author's list, not re-tested: raw HTML blocks such as `<pre>` can mislead.
- `:330-333`: `[-]` is rejected (PyYAML accepts it). Some `:`-leading flow values such as `[:-]` are accepted (PyYAML rejects).
- None of these occurs in the current repo (0 differences above).

### Git and cleanup
`git status --short --untracked-files=all` -> `?? .github/workflows/check.yml`, `?? tools/check_repo.py`; `git diff --stat` empty.
**Scratch not deleted:** `rm -rf "$TMPDIR/qa6"` (my repaired copy and probe scripts, qa-engineer scratch) was blocked for lack of approval, and I did not work around it. The author's card also reports a leftover `$TMPDIR/clean` in its own scratch, which I did not touch.

### Result

VERDICT: PASS. All six required items hold, with no regression or false alarm on the current repo; no defects found.

Current repo: exit 1 with exactly the 88 known errors (44 paperclip/claude + 44 paperclip/hermes AGENTS.md without description). Counts match the first review (1587 links in 7392 files, 1682 skills, 105/105 manifests, 114 versions) except zip links, 105 not 107: the 2 extra were empty `[..]()` placeholders with no target, so nothing is hidden. Repaired copy: exit 0.

Cases, exit 1 with only the expected errors: F2, `[- a]`, `{k: - v}`, J, J2, L, M, N, 3c, 3d, heading and table variants, list continuation, SKILL.md deleted or renamed (openclaw, hermes, pi, zip; rename also on the other four layout roots), and A, B, C, D, E, F, G, H, I, Q, R, S, T. H2 gave 69 errors, all expected (zero total, 62 folders, 6 sibling links to SKILL.md). K and valid YAML values: exit 0. Same results on Python 3.14.9, 3.12 and 3.11.13.

Known gaps (accepted): symlinked folders, a single deleted agent file, emptied zips, zips not compared with sources, a skill whose only file was SKILL.md. Unusual edges: false alarms for a link after `-->` on a comment's closing line and after an empty list item; raw HTML blocks (author-reported, not re-tested); minor flow-YAML differences from PyYAML. None affects current files.

Not verified: the workflow has not run on GitHub (nothing may be pushed); I ran its command locally. Repo unchanged: only the two new files, diff empty. Cleanup incomplete: recursive delete was blocked, so $TMPDIR/qa6 remains.
