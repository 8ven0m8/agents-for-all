#!/usr/bin/env python3
"""Tests for sync-upstream.py, against a throwaway upstream repository and throwaway agents."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "sync-upstream.py"


class Sync(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.up, self.mine = self.root / "up", self.root / "mine"
        (self.root / "repo/tools").mkdir(parents=True)
        shutil.copy2(SCRIPT, self.root / "repo/tools")
        self.lock = self.root / "repo/tools/upstream.lock"
        self.up.mkdir()
        self.git("init", "-q", "-b", "main")
        self.put("profiles/cto/SOUL.md", b"a\nb\nc\nd\ne\n")
        self.put("profiles/cfo/SOUL.md", b"money\n")
        self.put("skills/plan/SKILL.md", b"v1\n")
        self.put("skills/plan/logo.png", b"\x89PNG\0\xff1")
        self.put("skills/plan/notes.md", b"notes 1\n")
        base = self.commit()
        for agent in ("cto", "cfo"):
            (self.mine / agent).mkdir(parents=True)
            shutil.copy2(self.up / f"profiles/{agent}/SOUL.md", self.mine / agent)
        shutil.copytree(self.up / "skills/plan", self.mine / "cto/skills/plan")
        self.lock.write_text(json.dumps({"commit": base}))

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.up), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                              check=True, capture_output=True, text=True).stdout.strip()

    def put(self, path, data):
        (self.up / path).parent.mkdir(parents=True, exist_ok=True)
        (self.up / path).write_bytes(data)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "change")
        return self.git("rev-parse", "HEAD")

    def sync(self, *args, ok=True, profiles=None, **env):
        r = subprocess.run([sys.executable, str(self.root / "repo/tools/sync-upstream.py"), "--no-fetch", "--to", "main",
                            "--upstream", str(self.up), "--profiles", str(profiles or self.mine), *args],
                           capture_output=True, text=True, errors="replace",
                           env={**os.environ, "XDG_CACHE_HOME": str(self.root / "cache"), "HOME": str(self.root), **env})
        self.assertEqual(r.returncode == 0, ok, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def file(self, path):
        return (self.mine / path).read_bytes()

    def conflict(self):
        (self.mine / "cto/SOUL.md").write_bytes(b"a\nb\nMINE\nd\ne\n")
        self.put("profiles/cto/SOUL.md", b"a\nb\nTHEIRS\nd\ne\n")

    def test_dry_run_writes_nothing(self):
        self.put("profiles/cto/SOUL.md", b"new\n")
        self.commit()
        before = self.lock.read_bytes()
        self.sync()
        self.assertEqual((self.file("cto/SOUL.md"), self.lock.read_bytes()), (b"a\nb\nc\nd\ne\n", before))
        self.assertFalse((self.root / "cache").exists())

    def test_clean_merge_keeps_both_edits_and_backs_up(self):
        (self.mine / "cto/SOUL.md").write_bytes(b"MINE\nb\nc\nd\ne\n")
        self.put("profiles/cto/SOUL.md", b"a\nb\nc\nd\nTHEIRS\n")
        target = self.commit()
        self.sync("--apply")
        self.assertEqual(self.file("cto/SOUL.md"), b"MINE\nb\nc\nd\nTHEIRS\n")
        backup, = (self.root / "cache/agents-for-all/backups").glob("*/cto/SOUL.md")
        self.assertEqual(backup.read_bytes(), b"MINE\nb\nc\nd\ne\n")
        self.assertEqual(json.loads(self.lock.read_text())["commit"], target)

    def test_non_utf8_crlf_and_binary_survive(self):
        (self.mine / "cto/SOUL.md").write_bytes(b"caf\xe9\r\nb\r\nc\r\nd\r\ne\r\n")
        self.put("profiles/cto/SOUL.md", b"a\nb\nc\nd\nTHEIRS\n")
        self.put("skills/plan/logo.png", b"\x89PNG\0\xfe2")
        self.commit()
        self.sync("--apply")
        self.assertEqual(self.file("cto/SOUL.md"), b"caf\xe9\r\nb\r\nc\r\nd\r\nTHEIRS\r\n")
        self.assertEqual(self.file("cto/skills/plan/logo.png"), b"\x89PNG\0\xfe2")

    def test_binary_changed_on_both_sides_is_a_conflict(self):
        (self.mine / "cto/skills/plan/logo.png").write_bytes(b"\0mine")
        self.put("skills/plan/logo.png", b"\0theirs")
        self.commit()
        self.assertIn("CONFLICT", self.sync("--apply"))
        self.assertEqual(self.file("cto/skills/plan/logo.png"), b"\0mine")

    def test_ascii_locale_does_not_empty_files(self):
        self.put("profiles/cto/SOUL.md", "em dash \u2014\n".encode())
        self.commit()
        self.sync("--apply", LC_ALL="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        self.assertEqual(self.file("cto/SOUL.md"), "em dash \u2014\n".encode())

    def test_conflict_can_be_resolved_and_does_not_come_back(self):
        self.conflict()
        self.commit()
        self.assertIn("CONFLICT", self.sync("--apply"))
        self.assertEqual(self.file("cto/SOUL.md"), b"a\nb\nMINE\nd\ne\n")
        (self.mine / "cto/SOUL.md").write_bytes(b"a\nb\nBOTH\nd\ne\n")
        self.sync("--resolved", "cto/SOUL.md")
        self.put("profiles/cto/SOUL.md", b"a\nb\nTHEIRS\nd\nLATER\n")
        self.commit()
        self.assertNotIn("CONFLICT", self.sync("--apply"))
        self.assertEqual(self.file("cto/SOUL.md"), b"a\nb\nBOTH\nd\nLATER\n")

    def test_open_conflict_keeps_its_own_base(self):
        self.conflict()
        self.commit()
        self.sync("--apply")
        self.put("profiles/cfo/SOUL.md", b"more money\n")
        self.commit()
        self.assertIn("CONFLICT cto/SOUL.md", self.sync("--apply"))
        self.assertIn("cto/SOUL.md", json.loads(self.lock.read_text())["pending"])
        self.assertIn("still open", self.sync())

    def test_conflict_elsewhere_does_not_undo_or_miss_changes(self):
        self.conflict()
        self.put("profiles/cfo/SOUL.md", b"bad idea\n")
        self.commit()
        self.sync("--apply")
        (self.mine / "cfo/SOUL.md").write_bytes(b"money\n")   # the user reverts an upstream change
        self.put("skills/plan/SKILL.md", b"v2\n")
        self.commit()
        self.sync("--apply")
        self.assertEqual(self.file("cfo/SOUL.md"), b"money\n")
        self.assertEqual(self.file("cto/skills/plan/SKILL.md"), b"v2\n")

    def test_upstream_revert_reaches_the_user(self):
        self.conflict()
        self.put("profiles/cfo/SOUL.md", b"bad idea\n")
        self.commit()
        self.sync("--apply")
        self.put("profiles/cfo/SOUL.md", b"money\n")
        self.commit()
        self.sync("--apply")
        self.assertEqual(self.file("cfo/SOUL.md"), b"money\n")

    def test_edited_conflict_copy_is_never_overwritten(self):
        self.conflict()
        self.commit()
        before = self.lock.read_bytes()
        self.sync("--apply")
        copy, = (self.root / "cache/agents-for-all/conflicts").glob("*/cto/SOUL.md")
        copy.write_bytes(b"my careful merge\n")
        self.lock.write_bytes(before)
        self.sync("--apply")
        self.assertEqual(copy.read_bytes(), b"my careful merge\n")
        self.assertIn(b"<<<<<<<", copy.with_name("SOUL.md.2").read_bytes())

    def test_deleted_file_stays_deleted(self):
        (self.mine / "cto/skills/plan/notes.md").unlink()
        self.put("skills/plan/notes.md", b"notes 2\n")
        self.commit()
        self.assertIn("you deleted this file", self.sync("--apply"))
        self.assertFalse((self.mine / "cto/skills/plan/notes.md").exists())

    def test_non_ascii_names_and_executable_bit(self):
        self.put("skills/plan/caf\u00e9.md", b"hi\n")
        self.put("skills/plan/run.sh", b"#!/bin/sh\n")
        (self.up / "skills/plan/run.sh").chmod(0o755)
        self.commit()
        self.sync("--apply")
        self.assertEqual(self.file("cto/skills/plan/caf\u00e9.md"), b"hi\n")
        self.assertTrue(os.access(self.mine / "cto/skills/plan/run.sh", os.X_OK))

    def test_renamed_skill_keeps_the_users_copy(self):
        self.git("mv", "skills/plan", "skills/planning")
        self.commit()
        out = self.sync("--apply")
        self.assertIn("removed or renamed the skill plan", out)
        self.assertEqual(self.file("cto/skills/plan/SKILL.md"), b"v1\n")

    def test_agent_removed_upstream_is_kept(self):
        (self.up / "profiles/cto/SOUL.md").unlink()
        self.commit()
        self.assertIn("yours is kept", self.sync("--apply"))
        self.assertEqual(self.file("cto/SOUL.md"), b"a\nb\nc\nd\ne\n")

    def test_skill_shared_by_symlink(self):
        (self.mine / "cfo/skills").mkdir()
        (self.mine / "cfo/skills/plan").symlink_to(self.mine / "cto/skills/plan")
        (self.up / "skills/plan/notes.md").unlink()
        self.put("skills/plan/SKILL.md", b"v2\n")
        self.commit()
        self.sync("--apply")
        self.assertFalse((self.mine / "cto/skills/plan/notes.md").exists())
        self.assertEqual(self.file("cfo/skills/plan/SKILL.md"), b"v2\n")

    def test_wrong_profiles_folder_does_not_advance_the_lock(self):
        self.put("profiles/cto/SOUL.md", b"new\n")
        self.commit()
        before = self.lock.read_bytes()
        (self.root / "empty").mkdir()
        self.sync("--apply", ok=False, profiles=self.root / "empty")
        self.assertEqual(self.lock.read_bytes(), before)


if __name__ == "__main__":
    unittest.main()
