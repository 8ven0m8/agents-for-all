#!/usr/bin/env python3
"""Pull improvements from magnus919/hermes-profiles into your Hermes agents without losing your own changes.

Most agents here started as profiles from https://github.com/magnus919/hermes-profiles and were then
customised. This script does a three-way merge for every upstream file that changed since the last sync:

    base   = the upstream file at the last synced commit (tools/upstream.lock)
    theirs = the upstream file now
    ours   = your file in ~/.hermes/profiles/<agent>/...

  - You never touched the file      -> it is updated to the new upstream version.
  - Only you changed it             -> it is left alone.
  - Both changed it, no overlap     -> both sets of changes are merged.
  - Both changed the same lines     -> nothing is written; a conflict copy is saved for you to resolve.

It is a dry run unless you pass --apply. After applying, run `python3 build.py` to regenerate every platform.

    python3 tools/sync-upstream.py            # show what would change
    python3 tools/sync-upstream.py --apply    # merge clean changes, record the new upstream commit
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOCK = REPO / "tools" / "upstream.lock"
UPSTREAM_URL = "https://github.com/magnus919/hermes-profiles.git"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "agents-for-all"
PRIVATE = Path(os.environ.get("AGENTS_FOR_ALL_PRIVATE", Path.home() / ".config/agents-for-all/private.json"))


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True)
    if check and r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout


def show(repo, rev, path):
    r = subprocess.run(["git", "-C", str(repo), "show", f"{rev}:{path}"], capture_output=True)
    return r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None


def default_upstream():
    if os.environ.get("UPSTREAM_PROFILES"):
        return Path(os.environ["UPSTREAM_PROFILES"])
    if PRIVATE.exists():
        p = json.loads(PRIVATE.read_text()).get("upstream_profiles")
        if p:
            return Path(p)
    return CACHE / "hermes-profiles"


def merge3(ours, base, theirs):
    """Return (merged_text, clean) using git merge-file."""
    with tempfile.TemporaryDirectory() as d:
        o, b, t = (Path(d) / n for n in ("ours", "base", "theirs"))
        o.write_text(ours), b.write_text(base), t.write_text(theirs)
        r = subprocess.run(["git", "merge-file", "-p", "-L", "yours", "-L", "upstream-base", "-L", "upstream-new",
                            str(o), str(b), str(t)], capture_output=True)
        return r.stdout.decode("utf-8", "replace"), r.returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="write the merges (default: dry run)")
    ap.add_argument("--upstream", type=Path, default=default_upstream(), help="local clone of hermes-profiles")
    ap.add_argument("--profiles", type=Path, default=Path.home() / ".hermes" / "profiles", help="your Hermes profiles")
    ap.add_argument("--to", default="origin/main", help="upstream revision to sync to (default: origin/main)")
    ap.add_argument("--base", help="override the last-synced commit recorded in tools/upstream.lock")
    ap.add_argument("--no-fetch", action="store_true", help="don't fetch; use the clone as it is")
    a = ap.parse_args()

    up = a.upstream
    if not (up / ".git").exists():
        print(f"cloning upstream into {up} ...")
        up.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", UPSTREAM_URL, str(up)], check=True)
    elif not a.no_fetch:
        git(up, "fetch", "-q", "origin")

    lock = json.loads(LOCK.read_text()) if LOCK.exists() else {}
    base = a.base or lock.get("commit")
    if not base:
        sys.exit("no base commit: tools/upstream.lock is missing. Pass --base <upstream commit your agents came from>.")
    target = git(up, "rev-parse", a.to).strip()
    base = git(up, "rev-parse", base).strip()
    if base == target:
        print(f"Up to date with upstream ({target[:7]}). Nothing to merge.")
        return

    log = git(up, "log", "--format=  %h %ad %s", "--date=short", f"{base}..{target}")
    print(f"Upstream changes {base[:7]}..{target[:7]}:\n{log}")

    if not a.profiles.is_dir():
        sys.exit(f"profiles directory not found: {a.profiles}")
    agents = {p.name for p in a.profiles.iterdir() if (p / "SOUL.md").exists()}
    conflicts_dir = CACHE / "conflicts" / target[:7]
    plan = []      # (action, upstream_path, target_file, new_text)
    notes = []

    for line in git(up, "diff", "--name-status", "--no-renames", base, target, "--", "profiles", "skills").splitlines():
        status, path = line.split("\t", 1)
        parts = Path(path).parts
        targets = []
        if parts[0] == "profiles" and len(parts) >= 3:
            agent, rest = parts[1], Path(*parts[2:])
            if agent not in agents:
                if status == "A" and rest.name == "SOUL.md":
                    notes.append(f"new upstream agent available: {agent} (install it, then add it to build.py TEAMS)")
                continue
            if str(rest) == "profile.yaml":
                notes.append(f"{agent}: upstream changed which skills it wires in (see {path}); compare with your profile")
                continue
            if str(rest) != "SOUL.md":
                continue  # README/AGENTS.md/skill symlinks: packaging only, not used by your Hermes profile
            targets = [a.profiles / agent / "SOUL.md"]
        elif parts[0] == "skills" and len(parts) >= 3:
            skill, rest = parts[1], Path(*parts[2:])
            targets = [a.profiles / ag / "skills" / skill / rest for ag in sorted(agents)
                       if (a.profiles / ag / "skills" / skill / "SKILL.md").exists()]
            if not targets and status == "A" and rest.name == "SKILL.md":
                notes.append(f"new upstream skill available: {skill}")
        for f in targets:
            old, new = show(up, base, path), show(up, target, path)
            cur = f.read_text(errors="replace") if f.exists() else None
            if status == "D":
                if cur is None:
                    continue
                plan.append(("delete", path, f, None) if cur == old else ("keep (you edited a file upstream deleted)", path, f, None))
            elif cur is None:
                plan.append(("add", path, f, new))
            elif cur == new:
                continue
            elif old is None:  # both sides added this file independently
                merged, _ = merge3(cur, "", new)
                plan.append(("CONFLICT", path, f, merged))
            elif cur == old:
                plan.append(("update", path, f, new))
            elif old == new:
                continue
            else:
                merged, clean = merge3(cur, old, new)
                plan.append(("merge", path, f, merged) if clean else ("CONFLICT", path, f, merged))

    if not plan and not notes:
        print("Upstream changed nothing that your agents use.")
    for action, path, f, _ in plan:
        print(f"  {action:<8} {f.relative_to(a.profiles)}   <- {path}")
    for n in notes:
        print(f"  note     {n}")

    conflicts = [p for p in plan if p[0] == "CONFLICT"]
    if not a.apply:
        print("\nDry run. Re-run with --apply to write these changes.")
        return
    for action, path, f, text in plan:
        if action in ("update", "merge", "add"):
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(text)
        elif action == "delete":
            f.unlink()
        elif action == "CONFLICT":
            c = conflicts_dir / f.relative_to(a.profiles)
            c.parent.mkdir(parents=True, exist_ok=True)
            c.write_text(text)
    if conflicts:
        print(f"\n{len(conflicts)} conflict(s) were not written. Conflict copies with <<<<<<< markers are in {conflicts_dir}.")
        print("Resolve each one into your profile by hand, then re-run with --apply to record the sync.")
        return
    LOCK.write_text(json.dumps({"repo": UPSTREAM_URL, "commit": target, "synced": date.today().isoformat()}, indent=2) + "\n")
    print(f"\nApplied. tools/upstream.lock now points at {target[:7]}. Run `python3 build.py` to regenerate the platforms.")


if __name__ == "__main__":
    main()
