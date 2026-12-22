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
  - You deleted it                  -> it stays deleted.

Every file is backed up before it is changed or deleted (the path is printed). Files are handled as bytes, so
encodings and binary files survive, and each write either completes or leaves the old file in place.

It is a dry run unless you pass --apply. After applying, run `python3 build.py` to regenerate every platform.

    python3 tools/sync-upstream.py            # show what would change
    python3 tools/sync-upstream.py --apply    # merge clean changes, record the new upstream commit
    python3 tools/sync-upstream.py --resolved cto/SOUL.md   # after you have merged a conflict by hand
"""
import argparse
import json
import os
import stat
import subprocess
import sys
import tempfile
from datetime import date, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOCK = REPO / "tools" / "upstream.lock"
UPSTREAM_URL = "https://github.com/magnus919/hermes-profiles.git"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "agents-for-all"
PRIVATE = Path(os.environ.get("AGENTS_FOR_ALL_PRIVATE", Path.home() / ".config/agents-for-all/private.json"))


def git(repo, *args):
    r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True)
    if r.returncode != 0:
        sys.exit(f"git {' '.join(args)} failed:\n{r.stderr.decode('utf-8', 'replace').strip()}")
    return r.stdout


def show(repo, rev, path):
    """(content, mode) of an upstream file, or (None, None) if it doesn't exist at that commit."""
    entry = git(repo, "ls-tree", "-z", rev, "--", f":(literal){path}")
    if not entry:
        return None, None
    mode, _, blob = entry.split(b"\t", 1)[0].decode().split()
    return git(repo, "cat-file", "blob", blob), mode


def default_upstream():
    if os.environ.get("UPSTREAM_PROFILES"):
        return Path(os.environ["UPSTREAM_PROFILES"])
    if PRIVATE.exists():
        p = json.loads(PRIVATE.read_text(encoding="utf-8")).get("upstream_profiles")
        if p:
            return Path(p)
    return CACHE / "hermes-profiles"


def merge3(ours, base, theirs):
    """Return (merged_bytes, clean). Binary files can't be merged: that is a conflict holding upstream's version."""
    if any(b"\0" in x for x in (ours, base, theirs)):
        return theirs, False
    with tempfile.TemporaryDirectory() as d:
        files = [Path(d) / n for n in ("ours", "base", "theirs")]
        for f, data in zip(files, (ours, base, theirs)):
            f.write_bytes(data)
        r = subprocess.run(["git", "merge-file", "-p", "-L", "yours", "-L", "upstream-base", "-L", "upstream-new",
                            *map(str, files)], capture_output=True)
    if r.returncode > 127:
        return theirs, False
    return r.stdout, r.returncode == 0


def uses_crlf(data):
    return b"\0" not in data and b"\r\n" in data and data.count(b"\n") == data.count(b"\r\n")


def write_atomic(path, data, executable=False):
    """Replace path in one step, keeping its permissions. A failure leaves the old file untouched."""
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if path.exists() else 0o644
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(data)
            out.flush()
            os.fsync(out.fileno())
        os.chmod(tmp, mode | (0o111 if executable else 0))
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise


def write_new(path, data):
    """Write without ever replacing different content: add .2, .3 ... to the name instead."""
    candidate, n = path, 1
    while candidate.exists() and candidate.read_bytes() != data:
        n += 1
        candidate = path.with_name(f"{path.name}.{n}")
    if not candidate.exists():
        write_atomic(candidate, data)
    return candidate


def save_lock(commit, pending):
    data = {"repo": UPSTREAM_URL, "commit": commit, "synced": date.today().isoformat()}
    if pending:
        data["pending"] = dict(sorted(pending.items()))
    write_atomic(LOCK, (json.dumps(data, indent=2) + "\n").encode())


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(errors="backslashreplace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--apply", action="store_true", help="write the merges (default: dry run)")
    ap.add_argument("--resolved", action="append", default=[], metavar="AGENT/FILE",
                    help="mark a conflict as merged by hand, e.g. cto/SOUL.md (repeatable)")
    ap.add_argument("--upstream", type=Path, default=default_upstream(), help="local clone of hermes-profiles")
    ap.add_argument("--profiles", type=Path, default=Path.home() / ".hermes" / "profiles", help="your Hermes profiles")
    ap.add_argument("--to", default="origin/main", help="upstream revision to sync to (default: origin/main)")
    ap.add_argument("--base", help="override the last-synced commit recorded in tools/upstream.lock")
    ap.add_argument("--no-fetch", action="store_true", help="don't fetch; use the clone as it is")
    a = ap.parse_args()

    lock = json.loads(LOCK.read_text(encoding="utf-8")) if LOCK.exists() else {}
    # Conflicts not merged yet: "<agent>/<file>" -> {upstream path, the upstream commit your copy is based on}
    pending = lock.get("pending", {})
    if a.resolved:
        unknown = [r for r in a.resolved if r not in pending]
        if unknown:
            sys.exit(f"not an open conflict: {', '.join(unknown)}\nopen conflicts: {', '.join(pending) or 'none'}")
        for r in a.resolved:
            pending.pop(r, None)
        save_lock(lock["commit"], pending)
        print(f"Marked as resolved. Open conflicts: {', '.join(pending) or 'none'}")
        return

    up = a.upstream
    if not (up / ".git").exists():
        print(f"cloning upstream into {up} ...")
        up.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(["git", "clone", "-q", UPSTREAM_URL, str(up)], check=True)
    elif not a.no_fetch:
        git(up, "fetch", "-q", "origin")

    base = a.base or lock.get("commit")
    if not base:
        sys.exit("no base commit: tools/upstream.lock is missing. Pass --base <upstream commit your agents came from>.")
    target = git(up, "rev-parse", "--verify", f"{a.to}^{{commit}}").decode().strip()
    base = git(up, "rev-parse", "--verify", f"{base}^{{commit}}").decode().strip()
    if not a.profiles.is_dir():
        sys.exit(f"profiles directory not found: {a.profiles}")
    agents = {p.name for p in a.profiles.iterdir() if (p / "SOUL.md").exists()}
    if not agents:
        sys.exit(f"no agents found in {a.profiles} (expected <agent>/SOUL.md)")
    if base == target:
        print(f"Up to date with upstream ({target[:7]}). Nothing to merge.")
        if pending:
            print("Conflicts still open (merge by hand, then run --resolved <file>):\n  " + "\n  ".join(pending))
        return

    log = git(up, "log", "--format=  %h %ad %s", "--date=short", f"{base}..{target}").decode("utf-8", "replace")
    print(f"Upstream changes {base[:7]}..{target[:7]}:\n{log}")

    fields = git(up, "diff", "--name-status", "--no-renames", "-z", base, target, "--", "profiles", "skills").split(b"\0")
    changes = {os.fsdecode(p): s.decode() for s, p in zip(fields[::2], fields[1::2])}
    notes, work = [], {}   # work: "<agent>/<file>" -> (upstream path, base commit)
    for path, status in changes.items():
        parts = Path(path).parts
        if len(parts) < 3:
            continue
        rest = Path(*parts[2:])
        if parts[0] == "profiles":
            agent = parts[1]
            if agent not in agents:
                if status == "A" and str(rest) == "SOUL.md":
                    notes.append(f"new upstream agent available: {agent} (install it, then add it to build.py TEAMS)")
            elif str(rest) == "profile.yaml":
                notes.append(f"{agent}: upstream changed which skills it wires in (see {path}); compare with your profile")
            elif str(rest) == "SOUL.md" and status == "D":
                notes.append(f"upstream removed the agent {agent}; yours is kept")
            elif str(rest) == "SOUL.md":
                work[f"{agent}/SOUL.md"] = (path, base)
            continue  # README/AGENTS.md/skill symlinks: packaging only, not used by your Hermes profile
        skill = parts[1]
        users = [ag for ag in sorted(agents) if (a.profiles / ag / "skills" / skill / "SKILL.md").exists()]
        if show(up, target, f"skills/{skill}/SKILL.md")[0] is None:
            if users and str(rest) == "SKILL.md":
                notes.append(f"upstream removed or renamed the skill {skill}; your copies are kept ({', '.join(users)})")
            continue
        if not users and status == "A" and str(rest) == "SKILL.md":
            notes.append(f"new upstream skill available: {skill}")
        for ag in users:
            work[f"{ag}/skills/{skill}/{rest.as_posix()}"] = (path, base)
    for key, p in pending.items():
        if key.split("/")[0] in agents:
            work[key] = (p["path"], p["base"])

    plan, seen = [], set()   # plan: (action, key, upstream path, file, new content, executable, base commit)
    for key, (path, file_base) in sorted(work.items()):
        f = Path(os.path.realpath(a.profiles / key))
        if f in seen:   # a skill shared between agents through a symlink
            continue
        seen.add(f)
        (old, old_mode), (new, mode) = show(up, file_base, path), show(up, target, path)
        cur = f.read_bytes() if f.is_file() else None
        crlf = cur is not None and uses_crlf(cur) and b"\r\n" not in (new or b"")
        mine = cur.replace(b"\r\n", b"\n") if crlf else cur
        run = mode == "100755"

        def add(action, data=None):
            plan.append((action, key, path, f, data.replace(b"\n", b"\r\n") if crlf and data else data, run, file_base))

        if "120000" in (mode, old_mode):
            notes.append(f"{key}: upstream uses a symlink here; not synced")
        elif new is None:
            if cur is not None:
                add("delete" if mine == old else "keep (you edited a file upstream deleted)")
        elif cur is None:
            if old is None:
                add("add", new)
            else:
                notes.append(f"{key}: you deleted this file; upstream's new version was not installed")
        elif mine == new or old == new:
            continue
        elif old is None:   # both sides added this file independently
            add("CONFLICT", merge3(mine, b"", new)[0])
        elif mine == old:
            add("update", new)
        else:
            merged, clean = merge3(mine, old, new)
            add("merge" if clean else "CONFLICT", merged)

    if not plan and not notes:
        print("Upstream changed nothing that your agents use.")
    for action, key, path, *_ in plan:
        print(f"  {action:<8} {key}   <- {path}")
    for n in notes:
        print(f"  note     {n}")
    if not a.apply:
        print("\nDry run. Re-run with --apply to write these changes.")
        return

    backups = CACHE / "backups" / datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    conflicts_dir = CACHE / "conflicts" / target[:7]
    still_open = {k: p for k, p in pending.items() if k.split("/")[0] not in agents}
    copies = []
    for action, key, path, f, data, run, file_base in plan:
        if action in ("update", "merge", "delete") and f.exists():
            write_new(backups / key, f.read_bytes())
        if action in ("update", "merge", "add"):
            write_atomic(f, data, run)
        elif action == "delete":
            f.unlink()
        elif action == "CONFLICT":
            copies.append(write_new(conflicts_dir / key, data))
            still_open[key] = {"path": path, "base": file_base}
    save_lock(target, still_open)
    if backups.exists():
        print(f"\nBackups of every changed file: {backups}")
    if copies:
        print(f"\n{len(copies)} conflict(s) were not written to your agents. Copies to work from:")
        for c in copies:
            print(f"  {c}")
        print("Merge each one into your agent by hand, then run --resolved <agent>/<file>.")
    print(f"\nApplied. tools/upstream.lock now points at {target[:7]}. Run `python3 build.py` to regenerate the platforms.")


if __name__ == "__main__":
    main()
