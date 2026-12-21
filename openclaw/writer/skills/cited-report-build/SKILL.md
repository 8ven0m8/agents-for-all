---
name: cited-report-build
description: Use when a report needs numbered [n] citations across files.
---

# Cited report build (numbered citations across many files)

## Why
Hand-numbering [n] across an index, summary, several analysis files and a single client file breaks the moment one reference is added. Key the citations, let a script number them.

## Procedure
1. Put reference data in one Python file (`refs.py`): key (e.g. A01, B16), sort key, APA text, URL, tag, note. Number by sorting the sort key (APA order).
2. Write every report file with `[[A01,B16]]` placeholders in a `src/` folder. Never type a bare number.
3. `build.py` replaces placeholders with `[n, m]`, fills `<<REFS>>`, `<<TYPEINDEX>>`, `<<NREFS>>` markers, writes to the final pyramid paths, aborts on an unknown key, and prints unused keys. Drop or cite unused references before finishing.
4. After building, grep the output for `\[\[` (leftover placeholders) and for internal names that must not reach a client file.
5. Keep a short audit-fix log in the dossier layer when an audit is binding: one row per fix, with where it was applied.

## Rules that held up
- Never put a paraphrase inside quote marks. Quote only text the audit or source confirms, or paraphrase without marks.
- Mark abstract-only sources "(abstract)" in the reference entry.
- Preprints and working papers are not peer-reviewed: tag them [industry] with a note, and say so in the tag legend.
- When sources conflict on a rule (e.g. a regulatory threshold), show every figure with date and source and mark the status open. Do not pick one.
- Label every judgement "Our recommendation" or "inference"; fake or test-fixture numbers must be called fake wherever they appear.

## Environment pitfalls (headless kanban run)
- `execute_code` and `python3 -c` are blocked. Write a script file and run `python3 script.py` through the terminal.
- No pandoc. For .docx: convert Markdown to HTML with a small script, then `soffice --headless --infilter="HTML (StarWriter)" --convert-to docx:"MS Word 2007 XML" file.html`. Check by converting the docx to PDF and viewing a page image (Devanagari renders fine).
