#!/usr/bin/env python3
"""Generate every platform folder of this repo from live Hermes profiles.

    python3 build.py            # rebuild everything
    python3 build.py --check    # rebuild, then fail if any personal data slipped through

Hermes is the source of truth. Everything in hermes/, claude/, codex/, openclaw/,
paperclip/, elizaos/ and grok-bot/ is generated: never edit it by hand.
"""
import hashlib, json, os, re, shutil, subprocess, sys, zipfile
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.exit("build.py needs PyYAML (pip install pyyaml)")

REPO = Path(__file__).resolve().parent
HERMES = Path(os.environ.get("HERMES_ROOT", Path.home() / ".hermes"))
PROFILES = HERMES / "profiles"
PRIVATE = Path(os.environ.get("AGENTS_FOR_ALL_PRIVATE", Path.home() / ".config/agents-for-all/private.json"))
PRIV = json.loads(PRIVATE.read_text()) if PRIVATE.exists() else {}
UPSTREAM = Path(os.environ.get("UPSTREAM_PROFILES", PRIV.get("upstream_profiles", REPO.parent / "hermes-profiles")))
MARKET = "agents-for-all"
DOCS_DOMAIN = "agents.pranjalsapkota.com.np"
GH = "8ven0m8/agents-for-all"
VERSION = (REPO / "VERSION").read_text().strip()  # bump this file for every release; see CHANGELOG.md

# ----------------------------------------------------------------------------- roster
TEAMS = {
    "council": ["chair-agent", "optimistic-agent", "skeptic-agent", "realistic-agent", "ethicist-agent"],
    "executives": ["ceo", "cfo", "cto", "coo", "cmo", "cpo", "chro", "clo", "chief-of-staff"],
    "engineering": ["backend-engineer", "frontend-engineer", "platform-engineer", "data-engineer", "ml-engineer",
                    "site-reliability-engineer", "security-engineer", "qa-engineer", "debugger", "oss-contributor"],
    "planning": ["technical-architect", "data-architect", "implementation-planner", "spec-driven-development",
                 "product-manager", "orchestrator", "kanban-strategist", "reviewer", "verifier"],
    "research-writing": ["researcher", "data-scientist", "wonderer", "writer", "editor", "copy-editor",
                         "technical-writer", "seo-specialist", "curator"],
    "design": ["ux-designer", "brand-designer"],
}
TEAM_BLURB = {
    "council": "A five-member Democratic Council: a chair plus optimist, skeptic, realist and ethicist who debate and vote.",
    "executives": "C-suite agents: CEO, CFO, CTO, COO, CMO, CPO, CHRO, CLO and a Chief of Staff.",
    "engineering": "Hands-on engineers: backend, frontend, platform, data, ML, SRE, security, QA, debugging, open source.",
    "planning": "Architects, planners, product, orchestration, review and verification.",
    "research-writing": "Research, data science, writing, editing, SEO and curation.",
    "design": "UX and brand design.",
}
AGENTS = [a for t in TEAMS.values() for a in t]
TEAM_OF = {a: t for t, members in TEAMS.items() for a in members}
REPORTS_TO = {"ceo": None}
for a in ["cfo", "cto", "coo", "cmo", "cpo", "chro", "clo", "chief-of-staff"]:
    REPORTS_TO[a] = "ceo"
for a in TEAMS["engineering"] + ["technical-architect", "data-architect"]:
    REPORTS_TO[a] = "cto"
for a in ["implementation-planner", "spec-driven-development", "product-manager", "orchestrator",
          "kanban-strategist", "reviewer", "verifier"] + TEAMS["design"]:
    REPORTS_TO[a] = "cpo"
for a in TEAMS["research-writing"]:
    REPORTS_TO[a] = "cmo"
for a in TEAMS["council"]:
    REPORTS_TO[a] = None  # advisory board
TITLES = {"ceo": "Chief Executive Officer", "cfo": "Chief Financial Officer", "cto": "Chief Technology Officer",
          "coo": "Chief Operating Officer", "cmo": "Chief Marketing Officer", "cpo": "Chief Product Officer",
          "chro": "Chief Human Resources Officer", "clo": "Chief Legal Officer", "seo-specialist": "SEO Specialist",
          "qa-engineer": "QA Engineer", "ml-engineer": "ML Engineer", "ux-designer": "UX Designer",
          "oss-contributor": "Open Source Contributor", "chief-of-staff": "Chief of Staff", "chair-agent": "Council Chair",
          "optimistic-agent": "Council Optimist", "skeptic-agent": "Council Skeptic",
          "realistic-agent": "Council Realist", "ethicist-agent": "Council Ethicist"}


COUNCIL_DESC = {
    "chair-agent": "Runs the Democratic Council: frames the motion, moderates four debate rounds, tallies the vote and writes the verdict. Never argues a side.",
    "optimistic-agent": "Council member who argues for the strongest realistic upside of a proposal and turns risks into paths forward.",
    "skeptic-agent": "Council member who stress-tests every proposal: hidden assumptions, failure modes and the costs nobody mentioned.",
    "realistic-agent": "Council member who judges proposals by what is most likely to happen, not the best or worst case, and by whether they can actually be carried out.",
    "ethicist-agent": "Council member who asks whether a proposal is right, not just whether it will work: who it affects, whether it is fair to them, and whether it is honest.",
}


def title_of(a):
    return TITLES.get(a) or a.replace("-", " ").title()


# ----------------------------------------------------------------------------- skills policy
NEVER = set(PRIV.get("never_skills", []))              # personal skills, listed in the private config
HERMES_ONLY = {"orchestration-methodology"}           # needs Hermes Kanban tools
NOT_VENDORED = re.compile(r"^(figma-.*|remotion-.*|kurzgesagt-explainer)$")  # license unconfirmed: link instead

IMPORTANT = ["help-skills", "grill-me", "grill-with-docs", "to-spec", "to-tickets", "implement", "tdd",
             "code-review", "improve-codebase-architecture", "handoff-doc", "wait-what", "ask-matt",
             "artifact-pyramids", "executive-methodology", "verification-methodology", "research-methodology",
             "backend-engineering", "frontend-engineering", "platform-engineering", "data-engineering",
             "ml-engineering", "debugging-methodology", "review-methodology", "qa-methodology",
             "implementation-planning", "democratic-council-chair"]

# ----------------------------------------------------------------------------- privacy
# Personal terms live in a private config outside the repo (see PRIVATE above), so the filter
# itself never publishes what it filters. Generic patterns below always apply.
SOFT = [(re.compile(p), r) for p, r in PRIV.get("replace", [])]
HARD = re.compile("(?i)" + "|".join([r"/home/[a-z_][a-z0-9_-]*", r"[\w.+-]+@gmail\.com", r"@s\.whatsapp\.net",
                                     r"\b\d{10}@", r"\bbot\d{8,10}:"] + PRIV.get("block", [])))
if not PRIV:
    print("warning: no private config found; only generic privacy patterns are active", file=sys.stderr)


def scrub(text):
    for pat, rep in SOFT:
        text = pat.sub(rep, text)
    return text


# ----------------------------------------------------------------------------- Hermes -> portable wording
def translate(text):
    t = text
    t = re.sub(r"`?skill_view\(\s*(?:name\s*=\s*)?['\"]([\w:-]+)['\"]\s*,\s*file_path\s*=\s*['\"]([^'\"]+)['\"]\s*\)`?",
               r"read `\2` in the `\1` skill", t)
    t = re.sub(r"`?skill_view\(\s*(?:name\s*=\s*)?['\"]([\w:-]+)['\"]\s*\)`?", r"load the `\1` skill", t)
    t = re.sub(r"`?skill_view\(\)`?", "the skill loader", t)
    t = re.sub(r"`?\bskill_view\b`?", "the skill loader", t)
    t = re.sub(r"`?\bdelegate_task\b`?", "a subagent", t)
    t = re.sub(r"(?m)^\s*(compatibility|author):\s*Hermes Agent.*\n", "", t)
    return t


ORCH_GENERIC = """You route work through your platform's subagent or task feature:
- **Discover first.** Only delegate to specialists that actually exist in this environment. Never delegate to the Democratic Council agents (`chair-agent`, `optimistic-agent`, `skeptic-agent`, `realistic-agent`, `ethicist-agent`).
- **Fan out** with self-contained briefs. Each brief carries every decision the specialist depends on, because specialists cannot see each other's work. Start dependent tasks only after the work they depend on has landed, and pass context between them explicitly.
- **Judge completion.** When every subtask finishes, read the summaries and artifacts. If the goal isn't met, delegate more work. If it is, deliver the synthesis.
- **Genuine tradeoffs** (where a debate beats a decision): don't improvise a council. Recommend that the user take the question to the Democratic Council (run by `chair-agent`), stating the exact motion.
- You plan and route. You never execute implementation work yourself."""


CEO_GENERIC = """## Handing work to the company
I decide what gets done and why. I don't execute it. When a decision turns into work (building, researching, writing, analysing), I hand it to the orchestrator agent, who plans it and routes it to the right specialists.
- Delegate to the `orchestrator` agent with one self-contained brief: the goal, why it matters, the constraints (budget, deadline, what's out of scope), what done looks like, and which executive owns the outcome.
- Don't split the work into tasks or assign specialists myself. Decomposition and routing are the orchestrator's job.
- When the orchestrator reports back, I review the result against the brief. If it falls short, I say exactly what's missing instead of redoing the work.
- Genuine trade-offs that deserve a debate go to the Democratic Council, not to the orchestrator.
- Every delegated task costs a full agent run, so I tell the user what I'm delegating before the work starts.
"""


def ceo_generic(soul):
    return re.sub(r"## Handing work to the company\n.*?(?=\n## |\Z)", CEO_GENERIC.rstrip("\n") + "\n", soul, flags=re.S)


def orchestrator_generic(soul):
    lines, out, i = soul.split("\n"), [], 0
    while i < len(lines):
        if "Hermes Kanban" in lines[i]:
            out.append(ORCH_GENERIC)
            i += 1
            while i < len(lines) and lines[i].startswith("- "):
                i += 1
            continue
        out.append(lines[i])
        i += 1
    return "\n".join(out)


# ----------------------------------------------------------------------------- reading profiles
def load_yaml(p):
    try:
        return yaml.safe_load(p.read_text()) or {}
    except Exception:
        return {}


def upstream_index():
    idx = {}
    if UPSTREAM.exists():
        for f in UPSTREAM.rglob("*"):
            if f.is_file() and ".git" not in f.parts and "skills" in f.parts:
                idx.setdefault(str(f.relative_to(UPSTREAM)), f)
    return idx


UP = None
REPORT = {"replaced": [], "dropped": []}


def skill_dirs(agent):
    home = PROFILES / agent
    bundled = set()
    m = home / "skills" / ".bundled_manifest"
    if m.exists():
        bundled = {l.split(":")[0] for l in m.read_text().splitlines() if ":" in l}
    found = {}
    upstream_names = {f.parent.name for f in (UPSTREAM / "skills").glob("*/SKILL.md")} if UPSTREAM.exists() else set()
    for md in sorted((home / "skills").rglob("SKILL.md"), key=lambda m: (len(m.parts), str(m))):
        rel = md.parent.relative_to(home / "skills")
        if any(p.startswith(".") for p in rel.parts):
            continue
        if any((home / "skills" / Path(*rel.parts[:i]) / "SKILL.md").exists() for i in range(1, len(rel.parts))):
            continue  # nested inside another skill
        name = md.parent.name
        if (name in bundled and not (name in upstream_names and len(rel.parts) == 1)) or name in NEVER or NOT_VENDORED.match(name):
            continue
        if name == "frontend-design" and agent not in ("frontend-engineer", "ux-designer", "brand-designer"):
            continue
        found.setdefault(name, md.parent)
    return found


def copy_skill(src, dst, portable):
    """Copy one skill dir, scrubbing personal data. portable=True also translates Hermes wording."""
    dropped = []
    for f in sorted(src.rglob("*")):
        if not f.is_file() or any(p in ("__pycache__", ".git", "node_modules") for p in f.parts):
            continue
        rel = f.relative_to(src)
        out = dst / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            text = f.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            shutil.copy2(f, out)
            continue
        text = scrub(text)
        if HARD.search(text):
            key = str(Path("skills") / src.name / rel)
            up = next((v for k, v in UP.items() if k.endswith(f"{src.name}/{rel}")), None)
            if up is not None and not HARD.search(up.read_text(errors="ignore")):
                text = up.read_text()
                REPORT["replaced"].append(key)
            else:
                REPORT["dropped"].append(key)
                dropped.append(str(rel))
                continue
        if portable:
            text = translate(text)
        out.write_text(text)
    if dropped:  # remove index lines that point at dropped files
        for md in dst.rglob("*.md"):
            lines = md.read_text().splitlines(keepends=True)
            kept = [l for l in lines if not any(d in l for d in dropped)]
            if len(kept) != len(lines):
                md.write_text("".join(kept))


def agent_info(agent):
    home = PROFILES / agent
    cfg = load_yaml(home / "config.yaml")
    model = str((cfg.get("model") or {}).get("default") or (cfg.get("model") or {}).get("model") or "claude-sonnet-5-6")
    tier = "opus" if "opus" in model else "haiku" if "haiku" in model else "sonnet"
    prof = load_yaml(home / "profile.yaml")
    desc = COUNCIL_DESC.get(agent) or scrub(str(prof.get("description") or title_of(agent))).strip()
    soul = scrub((home / "SOUL.md").read_text())
    soul = re.sub(r"\A---\n.*?\n---\n", "", soul, flags=re.S).strip() + "\n"
    if HARD.search(soul):
        raise SystemExit(f"personal data left in {agent}/SOUL.md: {HARD.search(soul).group(0)!r}; fix the source profile")
    return {"name": agent, "model": model, "tier": tier, "desc": desc, "soul": soul,
            "skills": skill_dirs(agent), "toolsets": ((cfg.get("platform_toolsets") or {}).get("cli"))}


def portable_soul(info):
    s = info["soul"]
    if info["name"] == "orchestrator":
        s = orchestrator_generic(s)
    if info["name"] == "ceo":
        s = ceo_generic(s)
    return translate(s)


def portable_skills(info):
    return {k: v for k, v in info["skills"].items() if k not in HERMES_ONLY}


# ----------------------------------------------------------------------------- help-skills
HELP_SKILL = """---
name: help-skills
description: List every skill and command available to you in two sections, Important and Others. Use when the user types /help-skills or asks which skills or commands they have.
---

# /help-skills

List every skill (and slash command) that is available in this session, in exactly two sections.

**Important:** the skills from this list that are actually available, in this order, one per line as
`/<name>: <one-line description>`:

{important}

**Others:** every other available skill, grouped by plugin or category, names only, comma-separated.

Rules:
- Only list skills that really exist in this session. Never invent one.
- Use the exact invocation form for this platform (for example `/plugin:name` in Claude Code, `$name` in Codex, `/skill:name` in Pi).
- End with: "Run any of them by name. Full catalog: https://agents.pranjalsapkota.com.np/#skills"
"""


def help_skill_text():
    return HELP_SKILL.format(important="\n".join(f"- {n}" for n in IMPORTANT))


def write_help_skill(dst):
    (dst / "help-skills").mkdir(parents=True, exist_ok=True)
    (dst / "help-skills" / "SKILL.md").write_text(help_skill_text())


# ----------------------------------------------------------------------------- targets
def reset(path):
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)


def build_hermes(infos):
    root = REPO / "hermes"
    reset(root)
    helper = (REPO / "tools" / "help-skills.py").read_text()
    for info in infos:
        d = root / info["name"]
        d.mkdir()
        (d / "SOUL.md").write_text(info["soul"])
        (d / "profile.yaml").write_text(yaml.safe_dump({"description": info["desc"]}, sort_keys=False))
        for name, src in info["skills"].items():
            copy_skill(src, d / "skills" / TEAM_OF[info["name"]] / name, portable=False)
        (d / "scripts").mkdir()
        (d / "scripts" / "help-skills.py").write_text(helper)
        (d / "help-skills-important.txt").write_text("\n".join(IMPORTANT) + "\n")
        cfg = {"model": {"default": info["model"], "provider": "anthropic"},
               "quick_commands": {"help-skills": {"type": "exec",
                                                  "command": 'python3 "$HERMES_HOME/scripts/help-skills.py"',
                                                  "description": "List my skill commands (Important / Others)"}}}
        if info["toolsets"]:
            cfg["platform_toolsets"] = {"cli": info["toolsets"]}
        (d / "config.yaml").write_text("# Minimal config. Add your own settings with: hermes -p <agent> config set KEY VALUE\n"
                                       + yaml.safe_dump(cfg, sort_keys=False))
        dist = {"name": info["name"], "version": VERSION, "description": info["desc"], "author": "8ven0m8",
                "license": "MIT", "env_requires": [{"name": "ANTHROPIC_API_KEY", "description": "Anthropic API key",
                                                     "required": True}]}
        (d / "distribution.yaml").write_text(yaml.safe_dump(dist, sort_keys=False))
        (d / ".gitignore").write_text(".env\nauth.json\nmemories/\nsessions/\nstate.db*\nlogs/\ncache/\n")
    (root / "install-all.sh").write_text(HERMES_INSTALL)
    (root / "install-all.sh").chmod(0o755)


HERMES_INSTALL = """#!/usr/bin/env bash
# Install every agent in this folder into Hermes:  ./install-all.sh [--force] [agent ...]
set -euo pipefail
cd "$(dirname "$0")"
FORCE=""; NAMES=()
for a in "$@"; do [ "$a" = --force ] && FORCE="--force" || NAMES+=("$a"); done
[ ${#NAMES[@]} -eq 0 ] && for d in */; do NAMES+=("${d%/}"); done
ok=0; fail=0
for n in "${NAMES[@]}"; do
  if hermes profile install "./$n" -y $FORCE >/dev/null 2>&1; then echo "installed: $n"; ok=$((ok+1))
  else echo "FAILED: $n (run: hermes profile install ./$n)"; fail=$((fail+1)); fi
done
echo "installed $ok, failed $fail"
echo "Optional, lets the orchestrator assign Kanban work to these agents:"
echo "  hermes config set kanban.dispatch_profiles $(ls -d */ | tr -d / | grep -vE 'chair|optimistic|skeptic|realistic|ethicist' | paste -sd, -)"
"""


def plugin_json(name, desc, skills=True, agents=True):
    return {"name": name, "version": VERSION, "description": desc, "author": {"name": "8ven0m8", "url": f"https://github.com/{GH}"},
            "homepage": "https://agents.pranjalsapkota.com.np", "repository": f"https://github.com/{GH}", "license": "MIT",
            "keywords": ["agents", "skills", name]}


def build_claude(infos_by):
    root = REPO / "claude"
    reset(root)
    plugins = []
    for team, members in TEAMS.items():
        p = root / "plugins" / team
        (p / ".claude-plugin").mkdir(parents=True)
        (p / ".claude-plugin" / "plugin.json").write_text(json.dumps(plugin_json(team, TEAM_BLURB[team]), indent=2) + "\n")
        shutil.copy2(REPO / "tools" / "plugin-icon.png", p / ".claude-plugin" / "icon.png")  # directory listing icon
        (p / "agents").mkdir()
        for a in members:
            info = infos_by[a]
            fm = {"name": a, "description": info["desc"], "model": info["tier"]}
            (p / "agents" / f"{a}.md").write_text("---\n" + yaml.safe_dump(fm, sort_keys=False, width=1000, allow_unicode=True) + "---\n\n" + portable_soul(info))
            for name, src in portable_skills(info).items():
                if not (p / "skills" / name).exists():
                    copy_skill(src, p / "skills" / name, portable=True)
        plugins.append({"name": team, "source": f"./claude/plugins/{team}", "version": VERSION,
                        "description": TEAM_BLURB[team], "category": "agents"})
    hp = root / "plugins" / "help-skills"
    (hp / ".claude-plugin").mkdir(parents=True)
    (hp / ".claude-plugin" / "plugin.json").write_text(json.dumps(plugin_json("help-skills", "The /help-skills command: lists your skills as Important and Others."), indent=2) + "\n")
    shutil.copy2(REPO / "tools" / "plugin-icon.png", hp / ".claude-plugin" / "icon.png")
    write_help_skill(hp / "skills")
    plugins.append({"name": "help-skills", "source": "./claude/plugins/help-skills", "version": VERSION,
                    "description": "The /help-skills command: lists your skills as Important and Others.", "category": "productivity"})
    market = {"name": MARKET, "owner": {"name": "8ven0m8", "url": f"https://github.com/{GH}"},
              "description": "44 ready-made specialist agents (council, executives, engineering, planning, research and writing, design) with their skills.",
              "version": VERSION, "plugins": plugins}
    (REPO / ".claude-plugin").mkdir(exist_ok=True)
    (REPO / ".claude-plugin" / "marketplace.json").write_text(json.dumps(market, indent=2) + "\n")
    # Cowork uploads
    dist = root / "dist"
    dist.mkdir()
    for team in list(TEAMS) + ["help-skills"]:
        src = root / "plugins" / team
        with zipfile.ZipFile(dist / f"{team}.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(src.rglob("*")):
                if f.is_file():
                    zi = zipfile.ZipInfo(str(f.relative_to(src)), date_time=(2026, 1, 1, 0, 0, 0))
                    zi.compress_type = zipfile.ZIP_DEFLATED
                    zi.external_attr = 0o644 << 16
                    z.writestr(zi, f.read_bytes())


def toml_str(s):
    return '"""\n' + s.replace("\\", "\\\\").replace('"""', '\\"\\"\\"') + '"""'


def build_codex(infos):
    root = REPO / "codex"
    reset(root)
    (root / "agents").mkdir()
    for info in infos:
        skills = sorted(portable_skills(info))
        instr = portable_soul(info)
        if skills:
            instr += "\n\n## Your skills\nThese skills come from the `" + TEAM_OF[info["name"]] + f"` plugin of the {MARKET} marketplace: " + ", ".join(f"`{s}`" for s in skills) + ".\n"
        body = (f'name = "{info["name"].replace("-", "_")}"\n'
                f'description = {json.dumps(info["desc"])}\n'
                f"developer_instructions = {toml_str(instr)}\n")
        (root / "agents" / f'{info["name"]}.toml').write_text(body)
    (root / "install-agents.sh").write_text(CODEX_INSTALL)
    (root / "install-agents.sh").chmod(0o755)


CODEX_INSTALL = """#!/usr/bin/env bash
# Copy the agent definitions into Codex. Skills come from the plugin marketplace (see README).
set -euo pipefail
cd "$(dirname "$0")"
DEST="${CODEX_HOME:-$HOME/.codex}/agents"
mkdir -p "$DEST"
n=0
for f in agents/*.toml; do
  name=$(basename "$f")
  if [ "${1:-}" != "--only" ] || printf '%s\\n' "${@:2}" | grep -qx "${name%.toml}"; then cp "$f" "$DEST/$name"; n=$((n+1)); fi
done
echo "copied $n agents to $DEST"
"""


def build_openclaw(infos):
    root = REPO / "openclaw"
    reset(root)
    for info in infos:
        d = root / info["name"]
        d.mkdir()
        skills = portable_skills(info)
        for name, src in skills.items():
            copy_skill(src, d / "skills" / name, portable=True)
        write_help_skill(d / "skills")
        fm = {"schemaVersion": 1,
              "agent": {"id": info["name"], "name": title_of(info["name"])},
              "categories": [TEAM_OF[info["name"]]],
              "workspace": {"bootstrapFiles": {}},
              "skills": [{"path": f"skills/{n}"} for n in sorted(list(skills) + ["help-skills"])],
              "plugins": [], "mcpServers": {}, "automations": []}
        (d / "CLAW.md").write_text("---\n" + yaml.safe_dump(fm, sort_keys=False) + "---\n\n" + portable_soul(info))
        pkg = {"name": f"agents-for-all-{info['name']}", "version": VERSION, "description": info["desc"],
               "license": "MIT", "type": "module", "openclaw": {"template": "CLAW.md"}}
        (d / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")
    (root / "install-all.sh").write_text(OPENCLAW_INSTALL)
    (root / "install-all.sh").chmod(0o755)


OPENCLAW_INSTALL = """#!/usr/bin/env bash
# Add every agent template to your running OpenClaw gateway:  ./install-all.sh [agent ...]
set -euo pipefail
cd "$(dirname "$0")"
NAMES=("$@"); [ ${#NAMES[@]} -eq 0 ] && for d in */; do NAMES+=("${d%/}"); done
for n in "${NAMES[@]}"; do
  if openclaw templates add "./$n" >/dev/null; then echo "added: $n"; else echo "FAILED: $n (run: openclaw templates add ./$n)"; fi
done
"""


def build_paperclip(infos, infos_by):
    for runtime, adapter in (("hermes", "hermes_local"), ("claude", "claude_local")):
        root = REPO / "paperclip" / runtime
        reset(root)
        company = {"name": "Agents for All", "description": "A ready-made AI company: executives, engineers, planners, researchers, writers and designers, plus an advisory council.",
                   "slug": f"agents-for-all-{runtime}", "schema": "agentcompanies/v1", "version": VERSION, "license": "MIT",
                   "goals": ["Turn the owner's goals into shipped, verified work", "Keep strategy, engineering and product coherent"]}
        (root / "COMPANY.md").write_text("---\n" + yaml.safe_dump(company, sort_keys=False) + "---\n\n"
                                         + f"44 specialist agents organised as a company. Every agent runs on `{adapter}`.\n\n"
                                         "The CEO sits at the top. Executives report to the CEO; engineers and architects to the CTO; "
                                         "planning, product and design to the CPO; research and writing to the CMO. The Democratic Council "
                                         "is an advisory board with no manager.\n")
        ycfg = {"schema": "paperclip/v1", "agents": {}}
        seen = set()
        for info in infos:
            a = info["name"]
            skills = info["skills"] if runtime == "hermes" else portable_skills(info)
            for name, src in skills.items():
                if name not in seen:
                    copy_skill(src, root / "skills" / name, portable=(runtime == "claude"))
                    seen.add(name)
            fm = {"name": title_of(a), "title": title_of(a), "reportsTo": REPORTS_TO[a], "skills": sorted(list(skills) + ["help-skills"])}
            body = info["soul"] if runtime == "hermes" else portable_soul(info)
            (root / "agents" / a).mkdir(parents=True)
            (root / "agents" / a / "AGENTS.md").write_text("---\n" + yaml.safe_dump(fm, sort_keys=False) + "---\n\n" + body)
            ycfg["agents"][a] = {"adapter": {"type": adapter},
                                 "inputs": {"env": {"ANTHROPIC_API_KEY": {"kind": "secret", "requirement": "optional"}}}}
        write_help_skill(root / "skills")
        # Paperclip treats every AGENTS.md in the package as an employee: rename ones that live inside skills.
        for f in (root / "skills").rglob("AGENTS.md"):
            f.rename(f.with_name("AGENTS-guide.md"))
            for md in f.parents[0].parent.rglob("*.md") if f.parent.name == "references" else f.parent.rglob("*.md"):
                md.write_text(md.read_text().replace("AGENTS.md", "AGENTS-guide.md"))
        (root / ".paperclip.yaml").write_text(yaml.safe_dump(ycfg, sort_keys=False))
        (root / "README.md").write_text(f"# Agents for All ({adapter})\n\nImport with `paperclipai company import {GH}/paperclip/{runtime}` "
                                        "or from a local clone. Full guide: https://agents.pranjalsapkota.com.np/#paperclip\n")


ANTHROPIC_IDS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6", "haiku": "claude-haiku-5-5"}


def build_elizaos(infos):
    root = REPO / "elizaos"
    reset(root)
    (root / "characters").mkdir()
    for info in infos:
        soul = portable_soul(info)
        first = next((p.strip() for p in soul.split("\n\n") if p.strip() and not p.lstrip().startswith("#")), info["desc"])
        ch = {"name": title_of(info["name"]), "username": info["name"],
              "bio": [info["desc"], re.sub(r"\s+", " ", first)[:600]],
              "system": soul,
              "topics": [TEAM_OF[info["name"]].replace("-", " and "), title_of(info["name"]).lower()],
              "style": {"all": ["Stay in role and follow the operating principles in your system prompt",
                                "Be direct and concrete; lead with the answer"]},
              "plugins": ["@elizaos/plugin-sql", "@elizaos/plugin-anthropic", "@elizaos/plugin-bootstrap"],
              "settings": {"ANTHROPIC_LARGE_MODEL": ANTHROPIC_IDS[info["tier"]], "ANTHROPIC_SMALL_MODEL": ANTHROPIC_IDS["haiku"]}}
        (root / "characters" / f'{info["name"]}.json').write_text(json.dumps(ch, indent=2, ensure_ascii=False) + "\n")


def build_grok(infos):
    root = REPO / "grok-bot"
    reset(root)
    for info in infos:
        d = root / info["name"]
        d.mkdir()
        skills = portable_skills(info)
        for name, src in skills.items():
            copy_skill(src, d / "skills" / name, portable=True)
        write_help_skill(d / "skills")
        msg = (f"# {title_of(info['name'])}: Grok Bot setup message\n\n"
               "Create a new Bot, then paste everything below the line as your first message.\n\n---\n\n"
               f"You are my **{title_of(info['name'])}**. {info['desc']}\n\n"
               "Adopt the role, principles and working style below as your permanent instructions. "
               "After you confirm, I will send you your skills one at a time; save each one as a private skill with the same name.\n\n"
               + portable_soul(info))
        (d / "BOT.md").write_text(msg)


# ----------------------------------------------------------------------------- docs catalog
MP_SKILLS = {"ask-matt", "codebase-design", "code-review", "domain-modeling", "grill-with-docs", "implement",
             "implement-spec", "improve-codebase-architecture", "prototype", "pr", "research", "retro",
             "setup-matt-pocock-skills", "tdd", "to-spec", "to-tickets", "triage", "wayfinder", "wizard", "grilling",
             "grill-me", "handoff-doc", "teach", "to-questionnaire", "wait-what", "writing-for-agents"}


PI_DELEGATE = """
## Delegating in Pi
You delegate with the `subagent` tool; its description lists every agent you can call. Use a chain for steps that depend on each other and parallel tasks for independent ones. Give every task a self-contained brief, because subagents can't see this conversation.
"""

PI_COUNCIL = """---
description: Put a decision to the Democratic Council (four members debate, then vote)
argument-hint: "<decision or proposal>"
---
Run the Democratic Council on this decision: $@

Use the `subagent` tool for every step. Each task must be self-contained, because subagents can't see this conversation.

1. **Frame.** Run `chair-agent` with the decision. Ask for the motion (split into clauses if it mixes facts and values), the context and the decision criteria, with every unverified fact marked as such.
2. **Openings.** In parallel, give the chair's framing to `optimistic-agent`, `skeptic-agent`, `realistic-agent` and `ethicist-agent`. Ask each for an opening position from its own lens, under 250 words.
3. **Rebuttals.** In parallel, give each member all four openings. Ask it to answer the strongest point against its position and to flag anything ethically unresolved.
4. **Vote.** In parallel, give each member the full record. Ask for For, Against or Abstain, a confidence level, and what changed its mind.
5. **Verdict.** Run `chair-agent` with the full record. Ask for the verdict: the tally, the strongest arguments on each side, open risks and next steps.

Show me the verdict first, then a short summary of each round. The council advises; I decide.
"""

PI_COMPANY = """---
description: Hand a goal to the CEO, who delegates it through the orchestrator to the right specialists
argument-hint: "<goal>"
---
Use the `subagent` tool to run the `ceo` agent with this goal: $@

Include any context from this conversation the CEO needs, because it can't see it. When the CEO reports back, show me what was done, what was decided, and anything that needs my input.
"""

PI_README = """# Agents for All for Pi

Generated by `build.py`; don't edit files here by hand.

```bash
pi install git:github.com/{gh}
```

- `skills/`: every portable skill, including `help-skills`. Run one with `/skill:<name>`.
- `extensions/subagent/`: the `subagent` tool, vendored from the Pi examples (MIT, Earendil Inc.), with the 44 agents bundled in `agents/`.
- `prompts/`: `/council <decision>` runs the Democratic Council; `/company <goal>` hands a goal to the CEO.

Agents use the model of the session that calls them. To pin one, copy its file to `~/.pi/agent/agents/` and add a `model:` line; your copy overrides the bundled one.
"""


def build_pi(infos):
    root = REPO / "pi"
    reset(root)
    ext = root / "extensions" / "subagent"
    (ext / "agents").mkdir(parents=True)
    for f in ("index.ts", "agents.ts", "LICENSE"):
        shutil.copy2(REPO / "tools" / "pi-subagent" / f, ext / f)
    skills = {}
    for info in infos:
        own = portable_skills(info)
        for name, src in own.items():
            skills.setdefault(name, src)
        body = portable_soul(info)
        if info["name"] in ("ceo", "orchestrator", "chief-of-staff"):
            body = body.rstrip() + "\n" + PI_DELEGATE
        if own:
            body = body.rstrip() + "\n\n## Your skills\nLoad these with `/skill:<name>` or read them when the task calls for it: " + \
                ", ".join(f"`{n}`" for n in sorted(own)) + ". `/skill:help-skills` lists everything available.\n"
        fm = {"name": info["name"], "description": info["desc"]}
        (ext / "agents" / f"{info['name']}.md").write_text("---\n" + yaml.safe_dump(fm, sort_keys=False, width=1000, allow_unicode=True) + "---\n\n" + body)
    for name, src in sorted(skills.items()):
        copy_skill(src, root / "skills" / name, portable=True)
    write_help_skill(root / "skills")
    (root / "prompts").mkdir()
    (root / "prompts" / "council.md").write_text(PI_COUNCIL)
    (root / "prompts" / "company.md").write_text(PI_COMPANY)
    (root / "README.md").write_text(PI_README.format(gh=GH))
    pkg = {"name": MARKET, "version": VERSION, "private": True,
           "description": "44 ready-made specialist agents and their skills for Pi: executives, engineers, planners, researchers, writers, designers and a debating council.",
           "license": "MIT", "keywords": ["pi-package"], "homepage": f"https://{DOCS_DOMAIN}",
           "repository": {"type": "git", "url": f"git+https://github.com/{GH}.git"},
           "peerDependencies": {k: "*" for k in ("@earendil-works/pi-ai", "@earendil-works/pi-agent-core",
                                                 "@earendil-works/pi-coding-agent", "@earendil-works/pi-tui", "typebox")},
           "pi": {"extensions": ["./pi/extensions/subagent/index.ts"], "skills": ["./pi/skills"],
                  "prompts": ["./pi/prompts/*.md"], "changelogPath": "./CHANGELOG.md"}}
    (REPO / "package.json").write_text(json.dumps(pkg, indent=2) + "\n")


def skill_desc(src):
    fm = re.match(r"\A---\n(.*?)\n---", (src / "SKILL.md").read_text(errors="ignore"), re.S)
    try:
        d = (yaml.safe_load(fm.group(1)) or {}).get("description", "") if fm else ""
    except Exception:
        d = ""
    return translate(scrub(re.sub(r"\s+", " ", str(d)).strip()))


def build_catalog(infos):
    upnames = {f.parent.name for f in UPSTREAM.rglob("SKILL.md")} if UPSTREAM.exists() else set()
    skills = {}
    for info in infos:
        for name, src in info["skills"].items():
            e = skills.setdefault(name, {"name": name, "description": skill_desc(src), "agents": [],
                                         "source": "mattpocock/skills" if name in MP_SKILLS else
                                         "magnus919/hermes-profiles" if name in upnames else
                                         "anthropics/skills" if name == "frontend-design" else "original",
                                         "hermesOnly": name in HERMES_ONLY})
            e["agents"].append(info["name"])
    skills["help-skills"] = {"name": "help-skills", "description": "Lists every skill you have in two sections: Important and Others.",
                             "agents": [i["name"] for i in infos], "source": "original", "hermesOnly": False}
    cat = {"version": VERSION, "important": IMPORTANT,
           "teams": [{"id": t, "blurb": TEAM_BLURB[t], "agents": m} for t, m in TEAMS.items()],
           "agents": [{"name": i["name"], "title": title_of(i["name"]), "team": TEAM_OF[i["name"]],
                       "tier": i["tier"], "reportsTo": REPORTS_TO[i["name"]], "description": i["desc"],
                       "skills": sorted(i["skills"])} for i in infos],
           "skills": sorted(skills.values(), key=lambda e: e["name"])}
    (REPO / "docs").mkdir(exist_ok=True)
    (REPO / "docs" / "catalog.json").write_text(json.dumps(cat, indent=1, ensure_ascii=False) + "\n")


# ----------------------------------------------------------------------------- privacy gate
def privacy_gate():
    bad = []
    for top in ["hermes", "claude", "codex", "openclaw", "paperclip", "elizaos", "grok-bot", "pi", ".claude-plugin", "docs", "package.json"]:
        for f in ([REPO / top] if (REPO / top).is_file() else (REPO / top).rglob("*")):
            if f.is_file() and f.suffix != ".zip":
                m = HARD.search(f.read_text(errors="ignore").replace(DOCS_DOMAIN, ""))
                if m:
                    bad.append(f"{f.relative_to(REPO)}: {m.group(0)!r}")
    return bad


def main():
    global UP
    UP = upstream_index()
    missing = [a for a in AGENTS if not (PROFILES / a).is_dir()]
    if missing:
        sys.exit(f"missing Hermes profiles: {missing}")
    infos = [agent_info(a) for a in AGENTS]
    by = {i["name"]: i for i in infos}
    build_hermes(infos)
    build_claude(by)
    sys.path.insert(0, str(REPO / "tools"))
    import directory_edition
    problems = directory_edition.build(REPO)
    if problems:
        print("DIRECTORY EDITION FAILED:\n  " + "\n  ".join(problems))
        sys.exit(3)
    build_codex(infos)
    build_openclaw(infos)
    build_paperclip(infos, by)
    build_elizaos(infos)
    build_grok(infos)
    build_pi(infos)
    build_catalog(infos)
    rep = REPO / "tools" / "privacy-report.txt"
    rep.write_text("Files replaced with the upstream original (personal details in the local copy):\n"
                   + "\n".join(sorted(set(REPORT["replaced"]))) + "\n\nFiles dropped (personal details, no upstream original):\n"
                   + "\n".join(sorted(set(REPORT["dropped"]))) + "\n")
    bad = privacy_gate()
    print(f"built {len(infos)} agents for 8 platforms; replaced {len(set(REPORT['replaced']))} files, dropped {len(set(REPORT['dropped']))}")
    if bad:
        print("PRIVACY GATE FAILED:\n  " + "\n  ".join(bad[:50]))
        sys.exit(2)
    print("privacy gate: clean")


if __name__ == "__main__":
    main()
