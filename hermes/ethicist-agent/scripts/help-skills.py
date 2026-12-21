#!/usr/bin/env python3
"""/help-skills: list the active profile's skill slash commands in two sections.

Important = names listed in help-skills-important.txt (this dir) plus an optional
per-profile $HERMES_HOME/help-skills-important.txt. Only skills the profile actually
has (and hasn't disabled) are shown. Everything else goes under Others.
"""
import os, re, sys
from pathlib import Path

HOME = Path(os.environ.get("HERMES_HOME") or Path.home() / ".hermes")
HERE = Path(__file__).resolve().parent
PLATFORM = {"linux": "linux", "darwin": "macos", "win32": "windows"}.get(sys.platform, sys.platform)


def frontmatter(md: Path) -> dict:
    text = md.read_text(encoding="utf-8", errors="replace")
    m = re.match(r"^---\s*\n(.*?)\n---", text, re.S)
    if not m:
        return {}
    try:
        import yaml
        data = yaml.safe_load(m.group(1))
        return data if isinstance(data, dict) else {}
    except Exception:
        out = {}
        for line in m.group(1).splitlines():
            k, sep, v = line.partition(":")
            if sep and not line.startswith(" "):
                out[k.strip()] = v.strip().strip("\"'")
        return out


def disabled_skills() -> set:
    cfg = HOME / "config.yaml"
    try:
        import yaml
        data = yaml.safe_load(cfg.read_text()) or {}
        return set((data.get("skills") or {}).get("disabled") or [])
    except Exception:  # no PyYAML: read the skills.disabled block by hand
        out, in_skills, in_dis = set(), False, False
        for line in cfg.read_text().splitlines() if cfg.exists() else []:
            if re.match(r"^\S", line):
                in_skills, in_dis = line.startswith("skills:"), False
            elif in_skills and re.match(r"^  \S", line):
                in_dis = line.strip().startswith("disabled:")
            elif in_dis and line.strip().startswith("- "):
                out.add(line.strip()[2:].strip().strip("\"'"))
        return out


def slug(name: str) -> str:
    s = re.sub(r"[^a-z0-9-]+", "-", name.lower().replace("_", "-")).strip("-")
    return re.sub(r"-{2,}", "-", s)


def read_list(p: Path) -> list:
    if not p.exists():
        return []
    return [l.split("#")[0].strip() for l in p.read_text().splitlines() if l.split("#")[0].strip()]


def main():
    disabled = disabled_skills()
    skills = {}  # slug -> (category, description)
    root = HOME / "skills"
    for md in sorted(root.rglob("SKILL.md")):
        rel = md.relative_to(root).parts
        if any(p.startswith(".") for p in rel):
            continue
        fm = frontmatter(md)
        name = str(fm.get("name") or md.parent.name)
        plats = fm.get("platforms")
        if isinstance(plats, str):
            plats = [p.strip(" '\"") for p in plats.strip("[]").split(",") if p.strip()]
        if isinstance(plats, list) and plats and PLATFORM not in plats:
            continue
        if name in disabled:
            continue
        s = slug(name)
        if s and s not in skills:
            cat = rel[0] if len(rel) > 2 else "general"
            desc = re.sub(r"\s+", " ", str(fm.get("description") or "")).strip()
            skills[s] = (cat, desc)

    important = []
    for n in read_list(HERE / "help-skills-important.txt") + read_list(HOME / "help-skills-important.txt"):
        s = slug(n)
        if s in skills and s not in important:
            important.append(s)

    def short(d, n=70):
        return d if len(d) <= n else d[: n - 1].rstrip() + "…"

    profile = HOME.name if HOME.parent.name == "profiles" else "default"
    print(f"Skill commands — profile: {profile} ({len(skills)} total)\n")
    print("Important:")
    for s in important:
        print(f"  /{s} — {short(skills[s][1])}")
    if not important:
        print("  (none)")

    print("\nOthers:")
    by_cat = {}
    for s, (cat, _) in sorted(skills.items()):
        if s not in important:
            by_cat.setdefault(cat, []).append("/" + s)
    for cat in sorted(by_cat):
        print(f"  [{cat}] " + "  ".join(by_cat[cat]))
    print("\nType /<name> to run one. Edit the Important list: $HERMES_HOME/help-skills-important.txt")


if __name__ == "__main__":
    main()
