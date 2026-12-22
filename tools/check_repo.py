#!/usr/bin/env python3
"""Check the generated agent and skill packages before they reach users.

Usage: python3 tools/check_repo.py [ROOT]

ROOT defaults to the repository containing this script. Read-only, standard
library only (Python 3.11+). Exits 0 when clean and 1 when anything is wrong.
"""
import json
import os
import posixpath
import re
import sys
import tomllib
import zipfile
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

PLATFORMS = ("hermes", "claude", "codex", "openclaw", "paperclip", "elizaos", "grok-bot", "pi")
AGENT_PLATFORMS = ("claude", "codex", "elizaos", "hermes", "openclaw", "paperclip/claude", "paperclip/hermes", "pi")
SKILL_PLATFORMS = ("claude", "grok-bot", "hermes", "openclaw", "paperclip/claude", "paperclip/hermes", "pi")
# Where skill folders live. Each one must hold a SKILL.md.
SKILL_FOLDER = re.compile(r"(?:(?:(?:claude/plugins|openclaw|grok-bot)/[^/]+|paperclip/(?:claude|hermes)|pi)/skills"
                          r"|hermes/[^/]+/skills/[^/]+)/[^/]+(?=/)")
ZIP_SKILL_FOLDER = re.compile(r"skills/[^/]+(?=/)")


# ----------------------------------------------------------------- YAML subset
class YamlError(Exception):
    def __init__(self, line, message):
        super().__init__(message)
        self.line = line


KEY = re.compile(r"""("(?:[^"\\]|\\.)*"|'(?:[^']|'')*'|[^\s"'\[\]{}#&*!|>%@`,?:-][^#]*?|[?:-](?=\S)[^#]*?)[ \t]*:(?:[ \t]+|$)""")
ITEM = re.compile(r"-(?:[ \t]+|$)")
ESCAPES = {"0": "\0", "a": "\a", "b": "\b", "t": "\t", "\t": "\t", "n": "\n", "v": "\v", "f": "\f", "r": "\r",
           "e": "\x1b", " ": " ", '"': '"', "/": "/", "\\": "\\", "N": "\x85", "_": "\xa0", "L": "\u2028", "P": "\u2029"}


def resolve_plain(text):
    """Give unquoted scalars their YAML type, so `name: true` is not accepted as a string."""
    if text in ("", "~", "null", "Null", "NULL"):
        return None
    if text.lower() in ("true", "false", "yes", "no", "on", "off"):
        return text.lower() in ("true", "yes", "on")
    if re.fullmatch(r"[-+]?\d+", text):
        return int(text)
    if re.fullmatch(r"[-+]?(\d+\.\d*|\.\d+)([eE][-+]\d+)?", text):
        return float(text)
    return text


class Yaml:
    """The block and flow YAML used by frontmatter and manifests. Anchors, aliases and tags are rejected."""

    def __init__(self, lines, first_line=1):
        self.lines = list(lines)
        self.first = first_line
        self.i = 0

    def fail(self, message, index=None):
        raise YamlError(self.first + min(self.i if index is None else index, max(len(self.lines) - 1, 0)), message)

    def document(self):
        for index, line in enumerate(self.lines):
            bad = re.search("[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", line)
            if bad:
                self.fail("control character", index)
        value = self.node(-1) if self.peek() is not None else None
        if self.peek() is not None:
            self.fail("unexpected content or bad indentation")
        return value

    def peek(self):
        """Indent of the next meaningful line, or None at the end."""
        while self.i < len(self.lines):
            stripped = self.lines[self.i].strip()
            if stripped and not stripped.startswith("#"):
                line = self.lines[self.i]
                indent = len(line) - len(line.lstrip(" "))
                if line[indent] == "\t":
                    self.fail("tab used for indentation")
                return indent
            self.i += 1
        return None

    def node(self, parent):
        indent = self.peek()
        content = self.lines[self.i][indent:]
        if ITEM.match(content):
            return self.sequence(indent)
        if KEY.match(content):
            return self.mapping(indent)
        return self.value(content, parent)

    def mapping(self, indent):
        result = {}
        while (found := self.peek()) is not None and found >= indent:
            if found > indent:
                self.fail("bad indentation")
            content = self.lines[self.i][indent:]
            match = KEY.match(content)
            if not match:
                self.fail("expected `key: value`")
            key = match[1]
            if key[0] in "\"'":
                key = Yaml([key]).value(key, -1)
            if key in result:
                self.fail(f"duplicate key '{key}'")
            rest = content[match.end():]
            if rest and not rest.startswith("#"):
                result[key] = self.value(rest, indent)
                continue
            self.i += 1
            child = self.peek()
            if child is not None and (child > indent or child == indent and ITEM.match(self.lines[self.i][child:])):
                result[key] = self.node(indent)
            else:
                result[key] = None
        return result

    def sequence(self, indent):
        result = []
        while self.peek() == indent and (match := ITEM.match(self.lines[self.i][indent:])):
            rest = self.lines[self.i][indent + match.end():]
            if not rest or rest.startswith("#"):
                self.i += 1
                child = self.peek()
                result.append(self.node(indent) if child is not None and child > indent else None)
            elif ITEM.match(rest) or KEY.match(rest):  # compact `- key: value` or `- - item`
                self.lines[self.i] = " " * (indent + match.end()) + rest
                result.append(self.node(indent))
            else:
                result.append(self.value(rest, indent))
        return result

    def value(self, rest, indent):
        """A scalar or flow collection that starts on the current line."""
        head = rest[0]
        if head in "|>":
            return self.block(rest, indent)
        if head in "\"'[{":
            column = len(self.lines[self.i]) - len(rest)
            text = "\n".join([self.lines[self.i][column:]] + self.lines[self.i + 1:])
            value, end = self.quoted(text, 0) if head in "\"'" else self.flow(text, 0)
            used = text.count("\n", 0, end)
            tail = text[end:].split("\n", 1)[0]
            if tail.strip() and not re.match(r"[ \t]+#", tail):
                self.fail("unexpected text after closing quote or bracket", self.i + used)
            self.i += used + 1
            return value
        if head in "&*!":
            self.fail("anchors, aliases and tags are not supported (quote the value)")
        if head in "@`%,]}#" or re.match(r"[-?:](\s|$)", rest):
            self.fail(f"unquoted value cannot start with '{head}'")
        return self.plain(rest, indent)

    def plain(self, rest, indent):
        text, blanks, current = "", 0, rest
        while True:
            comment = re.search(r"(^|[ \t])#", current)
            piece = (current[:comment.start()] if comment else current).strip()
            if re.search(r":([ \t]|$)", piece):
                self.fail("unquoted value contains ': ' (quote it)")
            if text:
                text += "\n" * blanks if blanks else " "
            text += piece
            blanks = 0
            self.i += 1
            if comment:
                break
            while self.i < len(self.lines) and not self.lines[self.i].strip():
                blanks += 1
                self.i += 1
            if self.i >= len(self.lines):
                break
            line = self.lines[self.i]
            spaces = len(line) - len(line.lstrip(" "))
            if spaces <= indent or line.lstrip().startswith("#"):
                break
            if line[spaces] == "\t":
                self.fail("tab used for indentation")
            current = line
        return resolve_plain(text)

    def block(self, rest, indent):
        header = re.fullmatch(r"([|>])(?:([+-])([1-9])?|([1-9])([+-])?)?(?:[ \t]+(?:#.*)?)?", rest)
        if not header:
            self.fail("invalid block scalar header")
        style, chomp = header[1], header[2] or header[5]
        digit = header[3] or header[4]
        base = max(indent, 0)
        width = base + int(digit) if digit else None
        self.i += 1
        body = []
        while self.i < len(self.lines):
            line = self.lines[self.i]
            spaces = len(line) - len(line.lstrip(" "))
            if not line.strip():
                body.append(line[width:] if width is not None else "")
            elif spaces <= indent:
                break
            else:
                if width is None:
                    if line[spaces] == "\t":
                        self.fail("tab used for indentation")
                    width = spaces
                if spaces < width:
                    if line.lstrip().startswith("#"):
                        break
                    self.fail("bad indentation in block scalar")
                body.append(line[width:])
            self.i += 1
        trailing = 0
        while body and not body[-1]:
            body.pop()
            trailing += 1
        if style == "|":
            text = "\n".join(body)
        else:
            text, blanks, previous = "", 0, None
            for line in body:
                if not line:
                    blanks += 1
                    continue
                if previous is None:
                    text += "\n" * blanks
                elif previous[0] in " \t" or line[0] in " \t":
                    text += "\n" * (blanks + 1)
                else:
                    text += "\n" * blanks if blanks else " "
                text, blanks, previous = text + line, 0, line
        if chomp == "-":
            return text
        return text + ("\n" * (trailing + 1) if chomp == "+" else "\n") if body else ""

    def line_at(self, text, pos):
        return self.i + text.count("\n", 0, pos)

    def quoted(self, text, pos):
        quote, start, out, pos = text[pos], pos, [], pos + 1
        keep = 0  # escaped characters before this point survive line folding
        while pos < len(text):
            char = text[pos]
            if char == quote:
                if quote == "'" and text[pos + 1:pos + 2] == "'":
                    out.append("'")
                    pos += 2
                    continue
                return "".join(out), pos + 1
            if char == "\\" and quote == '"':
                code = text[pos + 1:pos + 2]
                if code == "\n":
                    pos += 2
                    while text[pos:pos + 1] in (" ", "\t"):
                        pos += 1
                    keep = len(out)
                    continue
                if code in ("x", "u", "U"):
                    size = {"x": 2, "u": 4, "U": 8}[code]
                    digits = text[pos + 2:pos + 2 + size]
                    if not re.fullmatch("[0-9a-fA-F]{%d}" % size, digits) or int(digits, 16) > 0x10FFFF:
                        self.fail("invalid escape in quoted value", self.line_at(text, pos))
                    out.append(chr(int(digits, 16)))
                    pos += 2 + size
                elif code in ESCAPES:
                    out.append(ESCAPES[code])
                    pos += 2
                else:
                    self.fail("invalid escape in quoted value", self.line_at(text, pos))
                keep = len(out)
                continue
            if char == "\n":
                while len(out) > keep and out[-1] in (" ", "\t"):
                    out.pop()
                blanks = 0
                pos += 1
                while pos < len(text) and text[pos] in " \t\n":
                    blanks += text[pos] == "\n"
                    pos += 1
                if re.match(r"(---|\.\.\.)(\s|$)", text[pos:pos + 4]):
                    break
                out.append("\n" * blanks if blanks else " ")
                keep = len(out)
                continue
            out.append(char)
            pos += 1
        self.fail("unclosed quote", self.line_at(text, start))

    def space(self, text, pos):
        return re.compile(r"(?:[ \t\n]+|(?<![^ \t\n])#[^\n]*)*").match(text, pos).end()

    def flow(self, text, pos):
        start, opener = pos, text[pos]
        closer = "]" if opener == "[" else "}"
        result = [] if opener == "[" else {}
        pos = self.space(text, pos + 1)
        while pos < len(text):
            if text[pos] == closer:
                return result, pos + 1
            key, pos = self.flow_node(text, pos)
            pos = self.space(text, pos)
            pair = text[pos:pos + 1] == ":"
            item = None
            if pair:
                pos = self.space(text, pos + 1)
                if text[pos:pos + 1] not in (",", closer):
                    item, pos = self.flow_node(text, pos)
                    pos = self.space(text, pos)
            if opener == "{":
                if isinstance(key, (list, dict)) or key in result:
                    self.fail("invalid or duplicate key in {...}", self.line_at(text, pos))
                result[key] = item
            else:
                result.append({str(key): item} if pair else key)
            if text[pos:pos + 1] == ",":
                pos = self.space(text, pos + 1)
            elif text[pos:pos + 1] != closer:
                break
        self.fail(f"unclosed or malformed '{opener}'", self.line_at(text, start))

    def flow_node(self, text, pos):
        head = text[pos:pos + 1]
        if head in ("[", "{"):
            return self.flow(text, pos)
        if head in ('"', "'"):
            return self.quoted(text, pos)
        match = re.compile(r"(?:(?!:(?:[ \t\n,\[\]{}]|$)|[ \t\n]#)[^,\[\]{}])+").match(text, pos)
        if not match or head in "&*!|>@`%#" or re.compile(r"-(?![^ \t\n,\[\]{}])").match(text, pos):
            self.fail("invalid value inside [...] or {...}", self.line_at(text, pos))
        return resolve_plain(" ".join(match[0].split())), match.end()


def parse_frontmatter(text):
    """Return (mapping, body_start_line). Raises YamlError."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].rstrip() != "---":
        raise YamlError(1, "missing frontmatter (file must start with '---')")
    for end in range(1, len(lines)):
        if lines[end].rstrip() == "---":
            break
    else:
        raise YamlError(1, "frontmatter has no closing '---'")
    data = Yaml(lines[1:end], first_line=2).document()
    if not isinstance(data, dict):
        raise YamlError(2, "frontmatter is not a mapping")
    return data, end + 1


# ------------------------------------------------------------- Markdown links
QUOTE = re.compile(r" {0,3}> ?")
LIST_MARKER = re.compile(r" {0,3}([-+*]|\d{1,9}[.)])(?: +|$)")
FENCE = re.compile(r" {0,3}(`{3,}(?=[^`]*$)|~{3,})")
COMMENT = re.compile(r" {0,3}<!--")
HEADING = re.compile(r" {0,3}#{1,6}(?: |$)")
RULE = re.compile(r" {0,3}(?:(?:- *){3,}|(?:\* *){3,}|(?:_ *){3,})$")
UNDERLINE = re.compile(r" {0,3}(?:=+|-+) *$")  # a heading underline only below a paragraph
TABLE_DELIMITER = re.compile(r"(?=.*\|)\|? *:?-+:? *(?:\| *:?-+:? *)*\|? *$")
DEFINITION = re.compile(r"""^[ \t]{0,3}(?:>[ \t]*)*\[(?!\^)(?:\\.|[^\]\\])+\]:[ \t]*(?:\n[ \t]*)?(<[^<>\n]*>|[^\s<]\S*)"""
                        r"""(?:[ \t]*(?:\n[ \t]*)?(?<=\s)(?:"[^"]*"|'[^']*'|\([^()]*\)))?[ \t]*$""", re.M)


def markdown_blocks(lines):
    """Return (first_line, text) for each run of inline Markdown.

    Code blocks and multi-line HTML comments are dropped. Inline constructs cannot
    pair across the pieces: paragraphs, headings, list items, quotes and table cells.
    """
    blocks, paragraph = [], []
    containers = []  # open quotes (None) and list items (their content indent)
    fence, comment, table = None, False, False

    def flush():
        if paragraph:
            blocks.append((paragraph[0][0], "\n".join(text for _, text in paragraph)))
            paragraph.clear()

    for number, line in enumerate(lines, 1):
        line = line.expandtabs(4)
        pos = matched = 0
        for width in containers:
            if width is None:
                if not (quote := QUOTE.match(line, pos)):
                    break
                pos = quote.end()
            elif not line[pos:].strip():
                pos = len(line)
            elif line.startswith(" " * width, pos):
                pos += width
            else:
                break
            matched += 1
        rest = line[pos:]
        if matched < len(containers):
            starts = (QUOTE, LIST_MARKER, FENCE, COMMENT, HEADING, RULE)
            if paragraph and rest.strip() and not any(start.match(rest) for start in starts):
                paragraph.append((number, rest.lstrip()))  # lazy continuation line
                continue
            flush()
            del containers[matched:]
            fence, comment, table = None, False, False
        if fence:
            if re.fullmatch(" {0,3}%s{%d,} *" % (fence[0], len(fence)), rest):
                fence = None
            continue
        if comment:
            end = rest.find("-->")
            if end >= 0:
                comment = False
                blocks.append((number, rest[end + 3:]))
            continue
        while not (RULE.match(rest) or paragraph and UNDERLINE.match(rest)):
            if quote := QUOTE.match(rest):
                width, end = None, quote.end()
            elif item := LIST_MARKER.match(rest):
                empty = not rest[item.end():].strip()
                # an empty item, or a number other than 1, cannot interrupt a paragraph
                if paragraph and (empty or item[1][:-1] not in ("", "1")):
                    break
                width = end = item.end(1) + 1 if empty or item.end() - item.end(1) > 4 else item.end()
            else:
                break
            flush()
            table = False
            containers.append(width)
            rest = rest[end:]
        following = lines[number].lstrip(" >\t") if number < len(lines) else ""
        if not rest.strip():
            flush()
            table = False
        elif not paragraph and rest.startswith("    "):
            table = False  # indented code block
        elif opening := FENCE.match(rest):
            flush()
            fence, table = opening[1], False
        elif COMMENT.match(rest):
            flush()
            table = False
            if "-->" in rest[rest.index("<!--") + 2:]:
                blocks.append((number, rest))
            else:
                comment = True
        elif HEADING.match(rest) or RULE.match(rest) or paragraph and UNDERLINE.match(rest):
            flush()
            table = False
            blocks.append((number, rest))
        elif table or "|" in rest and TABLE_DELIMITER.match(following):
            flush()
            table = True
            blocks += [(number, cell) for cell in re.split(r"(?<!\\)\|", rest)]
        else:
            paragraph.append((number, rest.lstrip()))
    flush()
    return blocks


def without_code_and_comments(text):
    """Blank out inline code spans and HTML comments in one block, keeping line numbers."""
    out, pos = list(text), 0
    token = re.compile(r"\\[\\`<]|<!--|`+")
    while match := token.search(text, pos):
        start, pos = match.start(), match.end()
        if match[0].startswith("\\"):
            continue
        if match[0] == "<!--":
            end = text.find("-->", start + 2)
            if end < 0:
                continue
            end += 3
        else:
            closing = re.compile(r"(?<!`)%s(?!`)" % match[0]).search(text, pos)
            if not closing:
                continue
            end = closing.end()
        for index in range(start, end):
            if out[index] != "\n":
                out[index] = " "
        pos = end
    return "".join(out)


def destination(text, pos):
    """Parse `dest "title")` after `](`. Return the destination, or None if this is not a link."""
    space = re.compile(r"[ \t]*(?:\n[ \t]*)?")
    pos = space.match(text, pos).end()
    if text[pos:pos + 1] == "<":
        match = re.compile(r"<((?:\\.|[^<>\n\\])*)>").match(text, pos)
        if not match:
            return None
        target, pos = match[1], match.end()
    else:
        start, depth = pos, 0
        while pos < len(text) and not text[pos].isspace():
            if text[pos] == "\\":
                pos += 1
            elif text[pos] == "(":
                depth += 1
            elif text[pos] == ")":
                if not depth:
                    break
                depth -= 1
            pos += 1
        target = text[start:pos]
    after = space.match(text, pos).end()
    title = re.compile(r""""(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|\((?:\\.|[^()\\])*\)""").match(text, after)
    if title and after > pos:
        after = space.match(text, title.end()).end()
    return target if text[after:after + 1] == ")" else None


def markdown_links(text):
    """Yield (line, target) for every rendered inline link, image and reference definition."""
    lines = text.replace("\r\n", "\n").split("\n")
    if lines[0].rstrip() == "---":
        for end in range(1, len(lines)):
            if lines[end].rstrip() == "---":
                lines[:end + 1] = [""] * (end + 1)
                break
    for first, block in markdown_blocks(lines):
        text = without_code_and_comments(block)
        for match in re.finditer(r"\]\(", text):
            depth, pos = 0, match.start() - 1
            while pos >= 0 and not (text[pos] == "[" and not depth):
                depth += {"]": 1, "[": -1}.get(text[pos], 0)
                pos -= 1
            if pos < 0 or (len(text[:pos]) - len(text[:pos].rstrip("\\"))) % 2:
                continue
            target = destination(text, match.end())
            if target is not None:
                yield first + text.count("\n", 0, match.start()), target
        for match in DEFINITION.finditer(text):
            target = match[1]
            yield first + text.count("\n", 0, match.start(1)), target[1:-1] if target.startswith("<") else target


# --------------------------------------------------------------------- checker
def printable(text):
    return "".join(c if c.isprintable() else repr(c)[1:-1] for c in text)


class Checker:
    def __init__(self, root):
        self.root = Path(os.path.realpath(root))
        self.errors = set()
        self.counts = Counter()
        self.files = []
        self.listings = {}
        self.version = None
        self.manifests = self.manifests_ok = self.versions = 0
        self.links, self.link_files = Counter(), Counter()  # keyed by "repository" or "zip"

    def error(self, path, message, line=None):
        self.errors.add((path, line or 0, message))

    # ---- reading
    def walk(self):
        def failed(exc):
            self.error(self.rel(exc.filename), f"cannot list directory: {exc.strerror}")

        for folder, dirs, files in os.walk(self.root, onerror=failed):
            dirs[:] = sorted(d for d in dirs if d != ".git")
            self.files += [self.rel(os.path.join(folder, f)) for f in sorted(files) if f != ".git"]

    def rel(self, path):
        return os.path.relpath(path, self.root).replace(os.sep, "/")

    def children(self, folder, directories):
        base = self.root / folder
        try:
            return sorted(f"{folder}/{p.name}" for p in base.iterdir() if p.is_dir() == directories)
        except FileNotFoundError:
            return []
        except OSError as exc:
            self.error(folder, f"cannot list directory: {exc.strerror}")
            return []

    def read(self, path):
        full = self.root / path
        try:
            if full.exists() and not full.is_file():
                self.error(path, "not a regular file")
                return None
            return full.read_bytes().decode("utf-8")
        except FileNotFoundError:
            self.error(path, "file is missing")
        except OSError as exc:
            self.error(path, f"cannot read file: {exc.strerror}")
        except UnicodeDecodeError as exc:
            self.error(path, f"not valid UTF-8 (byte offset {exc.start})")
        return None

    # ---- parsing; `label` is what error lines name
    def frontmatter(self, label, text):
        try:
            return parse_frontmatter(text)[0]
        except YamlError as exc:
            self.error(label, f"invalid frontmatter: {exc}", exc.line)
        except RecursionError:
            self.error(label, "invalid frontmatter: nested too deeply")
        return None

    def yaml_file(self, path):
        text = self.read(path)
        if text is None:
            return None
        lines = text.replace("\r\n", "\n").split("\n")
        if lines[0].rstrip() == "---":
            lines[0] = ""
        try:
            data = Yaml(lines).document()
        except YamlError as exc:
            self.error(path, f"invalid YAML: {exc}", exc.line)
            return None
        except RecursionError:
            self.error(path, "invalid YAML: nested too deeply")
            return None
        if not isinstance(data, dict):
            self.error(path, "YAML document is not a mapping")
            return None
        return data

    def json_text(self, label, text):
        def reject(constant):
            raise ValueError(f"{constant} is not allowed in JSON")

        self.manifests += 1
        if text is None:
            return None
        try:
            data = json.loads(text, parse_constant=reject)
        except json.JSONDecodeError as exc:
            self.error(label, f"invalid JSON: {exc.msg}", exc.lineno)
            return None
        except (ValueError, RecursionError) as exc:
            self.error(label, f"invalid JSON: {exc}")
            return None
        self.manifests_ok += 1
        if not isinstance(data, dict):
            self.error(label, "JSON document is not an object")
            return None
        return data

    def json_file(self, path):
        return self.json_text(path, self.read(path))

    # ---- assertions
    def require(self, label, data, *keys):
        """Each dotted key must hold a non-empty string."""
        for key in keys:
            value = data
            for part in key.split("."):
                value = value.get(part) if isinstance(value, dict) else None
            if value is None:
                self.error(label, f"'{key}' is missing or empty")
            elif not isinstance(value, str):
                self.error(label, f"'{key}' is not a string")
            elif not value.strip():
                self.error(label, f"'{key}' is empty")

    def check_version(self, label, data, where="version"):
        if self.version is None:
            return
        self.versions += 1
        value = data.get("version")
        if value is None or value == "":
            self.error(label, f"{where} is missing")
        elif str(value) != self.version:
            self.error(label, f"{where} is '{value}', VERSION says '{self.version}'")

    def non_empty(self, path):
        text = self.read(path)
        if text is not None and not text.strip():
            self.error(path, "file is empty")
        return text

    def markdown_agent(self, label, text, kind, platform):
        self.counts[kind, platform] += 1
        if text is not None and (data := self.frontmatter(label, text)) is not None:
            self.require(label, data, "name", "description")

    # ---- agents and their manifests
    def check_claude(self):
        for plugin in self.children("claude/plugins", True):
            path = f"{plugin}/.claude-plugin/plugin.json"
            self.counts["plugin.json", "claude"] += (self.root / path).is_file()
            if (data := self.json_file(path)) is not None:
                self.check_version(path, data)
            for agent in self.children(f"{plugin}/agents", False):
                if agent.endswith(".md"):
                    self.markdown_agent(agent, self.read(agent), "agents", "claude")

    def check_pi(self):
        for agent in self.children("pi/extensions/subagent/agents", False):
            if agent.endswith(".md"):
                self.markdown_agent(agent, self.read(agent), "agents", "pi")

    def check_paperclip(self):
        for runtime in ("claude", "hermes"):
            platform = f"paperclip/{runtime}"
            for folder in self.children(f"{platform}/agents", True):
                path = f"{folder}/AGENTS.md"
                text = self.read(path)
                if text is not None:
                    self.markdown_agent(path, text, "agents", platform)
            path = f"{platform}/COMPANY.md"
            if (text := self.read(path)) is not None:
                self.counts["COMPANY.md", platform] += 1
                if (data := self.frontmatter(path, text)) is not None:
                    self.check_version(path, data)

    def check_openclaw(self):
        for folder in self.children("openclaw", True):
            path = f"{folder}/CLAW.md"
            if (text := self.read(path)) is not None:
                self.counts["agents", "openclaw"] += 1
                if (data := self.frontmatter(path, text)) is not None:
                    self.require(path, data, "agent.id", "agent.name")
            path = f"{folder}/package.json"
            self.counts["package.json", "openclaw"] += (self.root / path).is_file()
            if (data := self.json_file(path)) is not None:
                self.require(path, data, "description")
                self.check_version(path, data)

    def check_hermes(self):
        for folder in self.children("hermes", True):
            if self.non_empty(f"{folder}/SOUL.md") is not None:
                self.counts["agents", "hermes"] += 1
            for name, keys in (("profile.yaml", ["description"]), ("distribution.yaml", ["name", "description"])):
                path = f"{folder}/{name}"
                self.counts[name, "hermes"] += (self.root / path).is_file()
                if (data := self.yaml_file(path)) is not None:
                    self.require(path, data, *keys)
                    if name == "distribution.yaml":
                        self.check_version(path, data)

    def check_codex(self):
        for path in self.children("codex/agents", False):
            if not path.endswith(".toml"):
                continue
            self.counts["agents", "codex"] += 1
            if (text := self.read(path)) is None:
                continue
            try:
                data = tomllib.loads(text)
            except (tomllib.TOMLDecodeError, RecursionError) as exc:
                line = re.search(r"at line (\d+)", str(exc))
                self.error(path, f"invalid TOML: {exc}", int(line[1]) if line else None)
                continue
            self.require(path, data, "name", "description")

    def check_elizaos(self):
        for path in self.children("elizaos/characters", False):
            if not path.endswith(".json"):
                continue
            self.counts["agents", "elizaos"] += 1
            if (data := self.json_file(path)) is None:
                continue
            self.require(path, data, "name")
            bio = data.get("bio")
            parts = bio if isinstance(bio, list) else [bio]
            if not parts or not all(isinstance(p, str) and p.strip() for p in parts):
                self.error(path, "'bio' is missing or empty")

    def check_grok(self):
        for folder in self.children("grok-bot", True):
            if self.non_empty(f"{folder}/BOT.md") is not None:
                self.counts["paste-in bots", "grok-bot"] += 1

    # ---- repository-level manifests
    def check_root_manifests(self):
        for path in ("package.json", "docs/catalog.json"):
            self.counts["manifest", path] += (self.root / path).is_file()
            if (data := self.json_file(path)) is not None:
                self.check_version(path, data)
        path = ".claude-plugin/marketplace.json"
        self.counts["manifest", path] += (self.root / path).is_file()
        if (data := self.json_file(path)) is None:
            return
        self.check_version(path, data)
        plugins = data.get("plugins")
        if not isinstance(plugins, list) or not plugins:
            self.error(path, "'plugins' is missing or empty")
            return
        for number, plugin in enumerate(plugins):
            if not isinstance(plugin, dict):
                self.error(path, f"plugins[{number}] is not an object")
                continue
            label = f"plugin '{plugin.get('name', number)}'"
            self.check_version(path, plugin, f"{label} version")
            source = plugin.get("source")
            if not isinstance(source, str) or not source.strip() or "\0" in source:
                self.error(path, f"{label} has no local 'source' path")
                continue
            target = Path(os.path.realpath(self.root / source))
            if not target.is_relative_to(self.root):
                self.error(path, f"{label} source points outside the repository")
            elif not target.is_dir() or not self.exact_case(os.path.normpath(self.root / source)):
                self.error(path, f"{label} source '{source}' does not exist")

    # ---- skills and links
    def check_skills(self):
        layout = {match[0] for path in self.files if (match := SKILL_FOLDER.match(path))}
        folders = set(layout)
        for path in self.files:
            parts = path.split("/")
            if parts[0] not in PLATFORMS or parts[-1] != "SKILL.md":
                continue
            folders.add(path.rsplit("/", 1)[0])
            platform = "/".join(parts[:2]) if parts[0] == "paperclip" else parts[0]
            self.markdown_agent(path, self.read(path), "skills", platform)
        present = set(self.files)
        for folder in layout:
            if f"{folder}/SKILL.md" not in present:
                self.error(folder, "skill folder has no SKILL.md")
        for path in self.files:
            parts = path.split("/")
            if path.lower().endswith(".md") and any("/".join(parts[:n]) in folders for n in range(1, len(parts))):
                if (text := self.read(path)) is not None:
                    self.check_links(path, text, "repository", lambda target, raw: self.disk_problem(path, target, raw))

    def exact_case(self, path):
        """True when every component below the root matches the on-disk spelling."""
        folder = str(self.root)
        relative = os.path.relpath(path, folder)
        if relative == ".":
            return True
        for part in relative.split(os.sep):
            if folder not in self.listings:
                try:
                    self.listings[folder] = set(os.listdir(folder))
                except OSError:
                    return False
            if part not in self.listings[folder]:
                return False
            folder = os.path.join(folder, part)
        return True

    def check_links(self, label, text, scope, problem):
        """The link rule for skill folders; `problem(target, raw)` says why a relative target fails."""
        self.link_files[scope] += 1
        for line, raw in markdown_links(text):
            url = re.sub(r"\\([!-/:-@\[-`{-~])", r"\1", raw)
            if re.match(r"[A-Za-z][A-Za-z0-9+.-]*:|//|#", url):
                continue
            target = unquote(re.split(r"[?#]", url, maxsplit=1)[0])
            if not target:
                continue
            self.links[scope] += 1
            if target.startswith("/"):
                self.error(label, f"link is an absolute path, so it points outside the {scope}", line)
            elif message := problem(target, raw):
                self.error(label, message, line)

    def disk_problem(self, path, target, raw):
        joined = os.path.normpath(os.path.join(self.root / path, "..", target))
        try:
            real = Path(os.path.realpath(joined))
            if not real.is_relative_to(self.root) or not Path(joined).is_relative_to(self.root):
                return f"link target '{raw}' is outside the repository"
            if not real.exists() or not self.exact_case(joined) or target.endswith("/") and not real.is_dir():
                return f"broken link: '{raw}' does not exist"
        except (OSError, ValueError):
            return f"broken link: '{raw}' is not a usable path"
        return None

    @staticmethod
    def zip_problem(entry, files, folders, target, raw):
        joined = posixpath.normpath(posixpath.join(posixpath.dirname(entry), target))
        if joined.split("/")[0] in ("..", ""):
            return f"link target '{raw}' is outside the zip"
        if joined not in folders and (joined not in files or target.endswith("/")):
            return f"broken link: '{raw}' does not exist"
        return None

    # ---- shipped zip files
    def check_zips(self):
        for path in self.children("claude/dist", False):
            if not path.endswith(".zip"):
                continue
            self.counts["zips", "claude/dist"] += 1
            try:
                with zipfile.ZipFile(self.root / path) as archive:
                    self.check_zip(path, archive)
            except Exception as exc:  # zipfile raises many unrelated types for damaged archives
                reason = exc.strerror if isinstance(exc, OSError) else str(exc)
                self.error(path, f"cannot open zip: {reason}")

    def check_zip(self, path, archive):
        manifest = ".claude-plugin/plugin.json"
        seen_manifest = False
        names = archive.namelist()
        files = {name for name in names if not name.endswith("/")}
        folders = {"."} | {"/".join(parts[:n]) for parts in (name.split("/") for name in names)
                           for n in range(1, len(parts))}
        skills = {match[0] for name in names if (match := ZIP_SKILL_FOLDER.match(name))}
        for folder in skills:
            if f"{folder}/SKILL.md" not in files:
                self.error(f"{path}!{folder}", "skill folder has no SKILL.md")
        skills |= {posixpath.dirname(name) for name in files if posixpath.basename(name) == "SKILL.md"}
        for info in archive.infolist():
            if info.is_dir():
                continue
            name = info.filename
            label = f"{path}!{name.lstrip('/')}"
            if name.startswith("/") or ".." in name.split("/"):
                self.error(label, "unsafe entry path")
            try:
                data = archive.read(info)  # also verifies the CRC
            except Exception as exc:
                self.error(label, f"cannot extract: {exc}")
                seen_manifest |= name == manifest
                continue
            parts = name.split("/")
            is_agent = len(parts) == 2 and parts[0] == "agents" and name.endswith(".md")
            is_skill = parts[-1] == "SKILL.md"
            linked = name.lower().endswith(".md") and any("/".join(parts[:n]) in skills for n in range(1, len(parts)))
            if not (name == manifest or is_agent or is_skill or linked):
                continue
            try:
                text = data.decode("utf-8")
            except UnicodeDecodeError as exc:
                self.error(label, f"not valid UTF-8 (byte offset {exc.start})")
                text = None
            if name == manifest:
                seen_manifest = True
                if (parsed := self.json_text(label, text)) is not None:
                    self.check_version(label, parsed)
            elif is_agent or is_skill:
                self.markdown_agent(label, text, "zip agents" if is_agent else "zip skills", "claude/dist")
            if linked and text is not None:
                self.check_links(label, text, "zip",
                                 lambda target, raw: self.zip_problem(name, files, folders, target, raw))
        if not seen_manifest:
            self.error(f"{path}!{manifest}", "file is missing")

    # ---- run and report
    def expected(self):
        for platform in AGENT_PLATFORMS:
            folder = {"claude": "claude/plugins", "codex": "codex/agents", "elizaos": "elizaos/characters",
                      "pi": "pi/extensions/subagent/agents"}.get(platform, platform)
            yield "agents", platform, folder
        for platform in SKILL_PLATFORMS:
            yield "skills", platform, platform
        yield "paste-in bots", "grok-bot", "grok-bot"
        yield "plugin.json", "claude", "claude/plugins"
        yield "package.json", "openclaw", "openclaw"
        yield "profile.yaml", "hermes", "hermes"
        yield "distribution.yaml", "hermes", "hermes"
        yield "COMPANY.md", "paperclip/claude", "paperclip/claude"
        yield "COMPANY.md", "paperclip/hermes", "paperclip/hermes"
        yield "manifest", ".claude-plugin/marketplace.json", ".claude-plugin/marketplace.json"
        yield "manifest", "package.json", "package.json"
        yield "manifest", "docs/catalog.json", "docs/catalog.json"
        for kind in ("zips", "zip agents", "zip skills"):
            yield kind, "claude/dist", "claude/dist"

    def run(self):
        self.walk()
        if (text := self.read("VERSION")) is not None:
            self.version = text.strip() or None
            if self.version is None:
                self.error("VERSION", "file is empty")
        for check in (self.check_claude, self.check_codex, self.check_elizaos, self.check_grok, self.check_hermes,
                      self.check_openclaw, self.check_paperclip, self.check_pi, self.check_root_manifests,
                      self.check_skills, self.check_zips):
            check()
        for kind, platform, folder in self.expected():
            if not self.counts[kind, platform]:
                self.error(folder, f"nothing found to check: {kind} for {platform}")

    def report(self):
        for path, line, message in sorted(self.errors):
            where = f"{path}:{line}" if line else path
            print(f"ERROR {printable(where)}: {printable(message).replace(printable(str(self.root)), '.')}")
        print("\nFiles checked (kind, platform):")
        for kind, platform, _ in self.expected():
            print(f"  {kind:<18} {platform:<32} {self.counts[kind, platform]}")
        print(f"Relative links checked: {self.links['repository']} (in {self.link_files['repository']} Markdown files)")
        print(f"Relative links checked in zips: {self.links['zip']} (in {self.link_files['zip']} Markdown files)")
        print(f"JSON manifests parsed: {self.manifests_ok} of {self.manifests}")
        print(f"Versions compared: {self.versions}")
        if self.errors:
            print(f"RESULT: FAILED with {len(self.errors)} error(s)")
            return 1
        print("RESULT: OK")
        return 0


def main(argv):
    if len(argv) > 2:
        print("usage: check_repo.py [ROOT]", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(errors="backslashreplace")
    checker = Checker(argv[1] if len(argv) == 2 else Path(__file__).resolve().parent.parent)
    checker.run()
    return checker.report()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
