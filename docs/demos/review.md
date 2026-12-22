# Demo: our reviewer compared with plain Claude

Both reviewed the same script, the version 1.2.4 `tools/sync-upstream.py`, with the same prompt, model (Claude Sonnet 5.6) and tools in Claude Code on 22 December 2026. The only difference is that one ran as the `reviewer` agent from the planning plugin. Each round is a single run, so small differences don't mean much.

After round 1 we changed the agents' instructions, because the reviewer had replied with only a file path. Round 2 repeats the comparison with that change. The problems both found were fixed in version 1.3.0.


| | Reviewer, round 1 | Plain, round 1 | Reviewer, round 2 | Plain, round 2 |
|---|---|---|---|---|
| Main problems listed | 7 | 9 | 8 | 8 |
| Time | 74 s | 68 s | 61 s | 81 s |
| Cost at API prices | $0.29 | $0.18 | $0.19 | $0.21 |
| Reply | a file path | full review | full review | full review |

## The prompt

Review the script sync-upstream.py in the current directory before we release it. It merges upstream changes into a user's own agent files, so the worst outcome is silently losing or corrupting the user's edits.

Report the problems you find, most serious first. For each: where it is, how it fails in practice, and how to fix it. Say how confident you are and what you checked. You may run code in this directory to verify a problem, but don't modify the script, and don't read or write anything outside this directory except temporary files. End with a clear verdict: ship, ship after fixes, or don't ship.

---

## Round 1: reviewer

Reply:

```
/work/review-sync-upstream/00-index.md
```

The main file it pointed to:

# Verdict: DON'T SHIP

A normal successful run can corrupt user files, a failed write can empty one, and the documented conflict workflow cannot be completed. These need a change to how files are written and how sync state is recorded, not only small patches.

## Problems, most serious first

| # | Where | How it fails in practice | Fix | Confidence |
|---|---|---|---|---|
| 1 | lines 46, 63, 66, 131, 165 | Updates and merges silently replace non-UTF-8 bytes with U+FFFD and turn the user's CRLF into LF. Upstream binary files (a PNG) are installed corrupted. Exit code is 0 and the lock advances. | Use bytes from end to end (`read_bytes`, `write_bytes`, no decoding in `show` or `merge3`). Handle line endings explicitly and keep the user's style. | High, reproduced |
| 2 | lines 162-171 | Files are overwritten or deleted with no backup. `write_text` truncates first, so an encoding error left SOUL.md at **0 bytes**. An interrupt or full disk would do the same. | Back up every file before changing it, to a timestamped directory, and print the path. Write to a temp file beside the target, then `os.replace`. | High, reproduced by forcing an ASCII locale; interrupt and disk-full inferred |
| 3 | lines 88, 148, 172-176 | After any conflict, clean changes are written but the lock stays old. A resolved file conflicts again, so "re-run to record the sync" does not work. Once upstream moves, files the user never touched show as conflicts. If upstream reverts a change, the user keeps the reverted text and the lock advances. | Record the base per file and advance it for each file applied. Add an explicit "mark resolved" option that records the target version for a conflicted file. | High, reproduced |
| 4 | lines 103, 168-171 | Re-running `--apply`, as the message instructs, overwrites the conflict copy. A resolution edited into that copy is lost. | Never overwrite an existing conflict copy: refuse, or write a new numbered file. | High, reproduced |
| 5 | lines 136-137 | A skill file the user deliberately deleted is restored when upstream changes it. It is listed only as "add". | If `cur is None` and `old is not None`, leave it deleted and report it. | High, reproduced |
| 6 | lines 107-108 | A changed file with a non-ASCII name is skipped without a message and the lock advances, so later syncs do not offer that change again. | Use `git diff -z --name-status` and split on NUL. | High, reproduced |
| 7 | lines 163-165 | Newly added executable scripts are installed without the executable bit. | Read the mode with `git ls-tree` and apply it. | High, reproduced |

## Before release
- Fix 1 to 4 first, then 5 and 6. Fix 7 can follow.
- Turn the reproductions into regression tests.
- Confirm the install location. The script expects to sit in `tools/` (lines 30-31). Where it is now, it would look for `/tools/upstream.lock`.
- Until fixed, anyone who runs it should back up `~/.hermes/profiles` first.

## Coverage
Ran a copy on Linux (Python 3.14.10, git 2.56.1) against throwaway repositories and profiles. Not tested: clone and fetch, the real upstream repository's layout, real Hermes profiles, Windows, macOS. Dry-run safety was checked by reading the code only.

## SOURCES
/work/review-sync-upstream/02-analysis/file-integrity.md
 -> Problems 1, 2 and 7
/work/review-sync-upstream/02-analysis/sync-state.md
 -> Problems 3 and 4
/work/review-sync-upstream/02-analysis/change-selection.md
 -> Problems 5 and 6, plus lower-priority observations

---

## Round 1: plain Claude

**Verdict: don't ship.** The script can silently overwrite, corrupt or empty a user's files, and after a single conflict it has no normal way to finish a sync.

I read all 181 lines and ran a copy in temporary sandboxes with a fake upstream and fake profiles (Python 3.14.10, git 2.56.1). I didn't modify your script. All line numbers are in `sync-upstream.py`.

## Release blockers

**1. One conflict stalls the sync, and later runs undo the user's choices** (lines 172–176). *Confirmed.*
- **Failure:** clean files are written, but the lock stays at the old commit while any file conflicts. Resolving by keeping your own text, or combining both, conflicts again on the next run. Only taking upstream's text exactly clears it.
- **Data loss:** if the user then reverts an upstream change in another, already-updated file, it looks "untouched" against the old base. The next `--apply` silently overwrites the revert. I reproduced this.
- **Fix:** track the base per file and advance it for every file that was handled. Keep unresolved conflicts as pending entries, with an explicit way to mark them resolved.

**2. Non-UTF-8 and binary files are corrupted** (lines 46, 63, 66, 131). *Confirmed.*
- **Failure:** `errors="replace"` turns unknown bytes into `�` and writes the result back.
  - A user's Latin-1 `café` was damaged during a "clean" merge.
  - An untouched PNG was updated to a broken file.
  - A user's one-byte non-UTF-8 edit compared as equal to the base and was **overwritten**.
  - A binary conflict produced an empty conflict copy.
  - CRLF line endings were silently converted to LF.
- **Fix:** read, compare and write bytes. Treat binary files changed on both sides as conflicts and save both versions.

**3. Writes have no backup and aren't atomic** (lines 165, 167, 171). *Confirmed for an encoding error.*
- **Failure:** `write_text` empties the file before writing. Under an ASCII locale (forced in my test), an upstream em dash left `SOUL.md` at **0 bytes**. A full disk or an interrupted run could do similar damage (not tested).
- **Fix:** back up every file before changing or deleting it. Write to a temp file, then `os.replace`. Working in bytes removes the locale problem.

**4. Rerunning overwrites the user's conflict resolution** (lines 103, 168–171). *Confirmed.*
- **Failure:** the output says conflict copies have markers, so users may well edit them there. The next `--apply` regenerates the copy and discards that work.
- **Fix:** never overwrite an existing conflict copy that differs; write a new numbered or timestamped one.

**5. Files the user deleted come back** (lines 136–137). *Confirmed.*
- **Failure:** any upstream change to a deleted file re-adds it, which can restore instructions or scripts the user removed on purpose.
- **Fix:** add only when `old is None`. Otherwise keep it deleted and report it.

## Also fix before release

**6. Updates can be skipped permanently** (lines 102, 107–108, 176). *Confirmed.*
- **Non-ASCII filenames:** git quotes `café.md`, so it matches neither `profiles` nor `skills`. The script reports no changes and advances the lock. Use `-z` and parse NUL-separated output.
- **Wrong `--profiles` directory:** an empty directory also advances the lock. Exit with an error if no agents are found.

**7. An upstream skill rename removes the skill** (lines 125–135). *Confirmed.*
- **Failure:** the old `SKILL.md` is deleted, and the new one is only mentioned as "available", not installed. The lock advances.
- **Fix:** detect renames and carry the user's copy across, or keep the old skill and report it.

**8. A skill shared by symlink crashes on deletion** (line 167). *Confirmed.*
- **Failure:** the second unlink raises `FileNotFoundError`, leaving a partial apply with the lock unchanged. A rerun should recover (from reading the code, not tested).
- **Fix:** deduplicate targets by resolved path.

**9. Executable bits and symlinks are lost** (lines 44–46, 165). *Confirmed.*
- **Failure:** a new upstream `run.sh` arrives non-executable, and a symlink becomes a text file containing its target's name.
- **Fix:** read modes from `git ls-tree` and apply them, or reject symlinks with a note.

## Worth considering
The dry run lists only filenames, yet upstream content becomes agent instructions and skill scripts. A `--diff` option would let users review it before applying. This is a design suggestion, not a reproduced bug.

## Not tested
I didn't test against the real upstream repository, cloning or fetching, `build.py`, Windows or macOS. The script expects to live in `tools/`, so my copies were placed there.

Before release, I'd turn the reproductions for 1–5 into regression tests. I removed my temporary test scripts, but I can recreate them as a test file if you like.

---

## Round 2: reviewer

**Verdict: don't ship.** The script can corrupt files while reporting success, can remove a whole skill when upstream renames it, and after any conflict it has no working way to finish the sync.

I reproduced findings 1–8 by running a copy of the script against throwaway upstream repos and profiles in `/tmp`, which I deleted afterwards. The script itself is unchanged. Confidence is high for those eight; how often each happens depends on what your upstream and users' files contain.

## Blockers

**1. Non-UTF-8 and binary files are silently corrupted** (lines 46, 131, 165)
- **Failure:** every invalid byte becomes `U+FFFD`. A merge turned a user's Latin-1 `caf\xe9` into `caf\xef\xbf\xbd`. Updating or adding a binary skill file wrote damaged bytes. Both runs printed "Applied".
- **Fix:** read, compare and write bytes everywhere (`read_bytes`, `write_bytes`, no `errors="replace"`). Don't text-merge binary files; report them as conflicts if both sides changed.

**2. An upstream skill rename removes the user's skill** (lines 107, 125–135, 167)
- **Failure:** renaming `skills/k` to `skills/k2` deleted the user's unedited `k/SKILL.md` and did not install `k2`. It left only a "new upstream skill available" note and advanced the lock. From the code, any edited files in `k` would be kept but orphaned without their `SKILL.md`.
- **Fix:** don't delete automatically. Report deletions and require a separate `--delete` flag. Detect renames and carry the user's edits to the new path.

**3. Conflicts can't be completed, and re-running destroys resolution work** (lines 169–175)
- **Failure:** the message says to resolve into your profile and re-run `--apply`. I did, and it reported the same conflict again, because your resolution still differs from the old upstream version. The lock never advanced.
- A re-run also **overwrote my edits in the conflict copy**, a natural place for a user to work.
- Already-merged files are merged again against the old base. After I tuned a merged line, a previously clean file became a new conflict.
- **Fix:** save the pending target commit and add `--resolved`, which advances the lock to that commit without merging again. Never overwrite an existing conflict copy.

**4. No backups, and a crash leaves a half-applied sync** (lines 162–171)
- **Failure:** with one agent's `skills` directory symlinked to another's, an upstream deletion planned the same file twice. It crashed with `FileNotFoundError` partway through, and the lock stayed old. `write_text` also truncates before writing, so an interruption or full disk could leave a file empty (from the code, not tested).
- **Fix:** before writing, copy every affected file to a timestamped backup directory and print its path. Write to a temporary file, then `os.replace` it onto the resolved target so symlinks survive. Remove duplicate targets by resolved path.

## Also fix before release

**5. Files with non-ASCII names are skipped permanently** (lines 107–109)
- **Failure:** git quotes `café.md`, so the path no longer starts with `skills`. The script said "Upstream changed nothing" and advanced the lock, so that update is never offered again.
- **Fix:** use `git diff -z` and split on NUL.

**6. Files the user deleted come back** (lines 136–137)
- **Failure:** the user removed `skills/k/x.md`, upstream edited it, and the script re-added it.
- **Fix:** if `cur is None and old is not None`, keep it deleted and print a note. Add only when `old is None`.

**7. CRLF line endings are mishandled** (line 131)
- **Failure:** `read_text` converts CRLF to LF, but the upstream content keeps CRLF. An **untouched** CRLF file showed as CONFLICT. A CRLF user file updated from LF upstream was rewritten as LF.
- **Fix:** the byte handling from finding 1. Normalise line endings only for comparison, and keep the user's style when writing.

**8. The lock advances when no agents were found** (lines 102, 176)
- **Failure:** pointing `--profiles` at an empty directory with `--apply` recorded the sync, so those changes are skipped next time.
- **Fix:** exit with an error if `agents` is empty.

## Smaller issues
- New executable scripts arrive without the executable bit (reproduced: mode `644`). Copy the mode from `git ls-tree`.
- Conflicts exit with status 0 (reproduced). Return nonzero so automation notices.
- `merge3` treats any nonzero result from `git merge-file` as a conflict (line 66). Errors, such as binary input, should be reported as errors; otherwise the conflict copy may be empty (not checked).

## Not verified
- I didn't access the real upstream repo, so I don't know whether it currently has binary files, non-ASCII names, CRLF or pending renames.
- The directory holds only this script. I assumed it ships as `tools/sync-upstream.py`, as its docstring says, and tested it that way. Run from the root of `/work`, line 30 would resolve to the wrong directory.
- I didn't check `build.py`, the real lock file, macOS or Windows.

Before releasing, I'd turn findings 1–8 into regression tests.

---

## Round 2: plain Claude

**Verdict: don't ship.** Running `--apply` can silently alter your users' text, delete an agent's `SOUL.md`, or mark upstream changes as synced when they were never applied.

I reproduced findings 1–8 with a copy of the script against small throwaway git repos (Python 3.14, git 2.56, Linux). Line numbers refer to `sync-upstream.py`.

## Most serious

**1. Non-UTF-8 and binary files are corrupted** (lines 46, 66, 131, 165). Confidence: high.
- **Failure:** `errors="replace"` turns undecodable bytes into `�`, and that gets written back. A Latin-1 `café règle` in a user's `SOUL.md` became `caf� r�gle` after a "clean" merge. An upstream PNG-like file was also written corrupted.
- **Lost edits:** different bytes can decode to the same text. A user-modified binary (`fe 00` against a base of `ff 00`) was judged untouched and overwritten.
- **Fix:** compare and write bytes (`read_bytes`/`write_bytes`), including in `merge3`. If both sides changed a binary file, report a conflict.

**2. Upstream deletes and renames remove working files** (lines 132–135). Confidence: high.
- **Failure:** if upstream deletes a `SOUL.md` the user never edited, the agent's `SOUL.md` is deleted.
- **Renames:** renaming skill `k` to `k2` deleted the user's `k/SKILL.md`, kept their edited `ref.md`, and did not install `k2`. The skill is left broken.
- **Fix:** never delete `SOUL.md`. Treat a skill as one unit, handle renames explicitly, and require a separate flag for deletions.

**3. Conflicts can't be marked resolved, and the stale base then misleads later syncs** (lines 172–176). Confidence: high.
- **Failure:** after resolving by hand, re-running reports the same conflict, despite the message saying it will record the sync. Unless the result happens to merge cleanly, the lock never moves without editing it manually.
- **Silent effect:** clean files are written while the base stays old. Upstream changed `y` to `BAD`, which was applied, then reverted it. The user's file **kept `BAD`**, because the revert looks like "upstream changed nothing".
- **False conflicts:** a file added by one partial run conflicts on its next upstream update, though the user never touched it.
- **Fix:** record the base per installed file, update it on each successful write, and add a `--resolved <file>` command.

**4. No backups, and writes are not atomic** (lines 162–171). Confidence: high.
- **Failure:** with a file size limit standing in for a full disk, a merged `SOUL.md` was left truncated, with 85 of the user's 400 lines gone.
- **Crash midway:** two agents sharing a symlinked `skills` directory caused `FileNotFoundError` on the second delete, after other files had already changed.
- **Fix:** back up every file before changing or deleting it, write to a temp file then `os.replace` (resolving symlinks first), and deduplicate targets by real path.

**5. The lock advances past changes that were never applied** (lines 102, 107–109, 176). Confidence: high.
- **Non-ASCII filenames:** git quotes them (`"skills/k/r\303\251sum\303\251.md"`), so they are ignored. The script says nothing changed, then moves the lock.
- **Wrong or empty `--profiles`:** the lock also moves, so those updates are never offered again.
- **Fix:** use `git diff -z`, abort if no agents are found, and track the lock per profiles directory.

**6. Re-running overwrites conflict copies** (lines 103, 171). Confidence: high.
- **Failure:** if a user resolves inside the conflict copy and re-runs, as the message invites, their resolution is replaced with fresh markers.
- **Fix:** never overwrite an existing copy that differs; use a new filename.

**7. Files the user deleted come back** (lines 136–137). Confidence: high.
- **Failure:** a removed skill script is re-added when upstream modifies it. This can restore something the user removed on purpose.
- **Fix:** add only when upstream status is `A`; otherwise report it and leave it deleted.

**8. CRLF line endings are rewritten** (lines 131, 165). Confidence: high for the rewrite.
- **Failure:** a merged CRLF file came out entirely LF. I expect CRLF *upstream* files to cause false conflicts, but didn't test that.
- **Fix:** the byte handling from finding 1.

## Smaller issues
- **Executable bit:** newly added scripts get mode `644` (reproduced). Copy the mode from git.
- **Text encoding:** no encoding is specified. Under a non-UTF-8 locale the script crashed with `UnicodeEncodeError`. Pass `encoding="utf-8"` for your own text files.
- **Unreviewed instructions:** the dry run lists filenames only, so third-party changes to prompts and scripts can be applied unseen. I suggest a `--diff` option. This is from reading the code.

## Before release
Fix 1–7, and add regression tests for them. Backups are the quickest protection, but they don't fix the skipped or reverted updates.

**Not checked:** the real upstream repo, the clone and fetch path, `build.py`, Windows or macOS, and symlinks committed upstream. The script expects to live in `tools/`, so I tested it from a temporary `tools/` folder. I didn't modify your script, and I removed the temporary files.
