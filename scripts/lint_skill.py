#!/usr/bin/env python3
"""Validate the structure of a SKILL.md file.

Usage:
    python scripts/lint_skill.py [SKILL.md ...]

Exit codes:
    0  no errors (warnings allowed)
    1  one or more errors
    2  file missing or bad usage
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_LINES = 500
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF\U00002600-\U000027BF\U00002B00-\U00002BFF\U0000FE0F]")
PLACEHOLDER_RE = re.compile(r"\b(TODO|TBD|FIXME)\b")
PATH_RE = re.compile(r"\b(?:references|scripts)/[A-Za-z0-9_.-]+\.(?:md|py|sh)\b")
HEADING_RE = re.compile(r"^#{1,6}\s+\S")

REQUIRED_SECTIONS = [
    ("Warmup", re.compile(r"^##\s+Warmup\b", re.I)),
    ("Rule 1: Task-Shift Detection", re.compile(r"^##\s+Rule\s*1\b.*Task[- ]Shift Detection", re.I)),
    ("Rule 2: Minimal-Context Rule", re.compile(r"^##\s+Rule\s*2\b.*Minimal[- ]Context Rule", re.I)),
    ("Rule 3: Silent Ledger", re.compile(r"^##\s+Rule\s*3\b.*Silent Ledger", re.I)),
    ("Rule 4: Phase Handoff", re.compile(r"^##\s+Rule\s*4\b.*Phase Handoff", re.I)),
    ("Safety Override", re.compile(r"^##\s+Safety Override\b", re.I)),
]


def split_frontmatter(text: str):
    """Return (frontmatter lines, body, error). error is None on success."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, text, "file must start with a --- frontmatter block"
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "\n".join(lines[i + 1:]), None
    return None, text, "frontmatter block has no closing ---"


def parse_fields(lines):
    """Parse simple `key: value` frontmatter, including folded blocks."""
    fields = {}
    current = None
    buf = []

    def flush():
        if current is None:
            return
        parts = [p for p in buf if p and p not in (">", "|", ">-", "|-")]
        value = " ".join(parts).strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
            value = value[1:-1]
        fields[current] = value

    for line in lines:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):(.*)$", line)
        if m and not line[0].isspace():
            flush()
            current = m.group(1)
            buf = [m.group(2).strip()]
        elif current is not None:
            buf.append(line.strip())
    flush()
    return fields


def lint(path: Path):
    errors, warnings, notes = [], [], []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return ["file is not valid UTF-8"], [], []
    except OSError as exc:
        return [f"cannot read file: {exc}"], [], []

    fm_lines, body, fm_error = split_frontmatter(text)
    if fm_error:
        errors.append(f"frontmatter: {fm_error}")
        fm = {}
    else:
        fm = parse_fields(fm_lines)

    name = fm.get("name", "")
    desc = fm.get("description", "")
    if not name:
        errors.append("frontmatter: missing name")
    elif len(name) > 64 or not NAME_RE.match(name):
        errors.append(f"frontmatter: name {name!r} must be lowercase letters, digits and hyphens (max 64 chars)")
    if not desc:
        errors.append("frontmatter: missing description")
    else:
        if len(desc) < 40:
            errors.append(f"frontmatter: description is {len(desc)} chars; too short to trigger reliably (min 40)")
        if len(desc) > 1024:
            errors.append(f"frontmatter: description is {len(desc)} chars; max is 1024")

    if not body.strip():
        errors.append("body: empty after frontmatter")

    lines = text.splitlines()
    body_lines = len(body.splitlines())
    if len(lines) > MAX_LINES:
        errors.append(f"size: file has {len(lines)} lines; max is {MAX_LINES}")
    elif body_lines > MAX_LINES:
        errors.append(f"size: body has {body_lines} lines; max is {MAX_LINES}")

    heading_idx = [i for i, ln in enumerate(lines) if HEADING_RE.match(ln)]
    headings = [lines[i] for i in heading_idx]

    for label, pattern in REQUIRED_SECTIONS:
        if not any(pattern.match(ln) for ln in headings):
            errors.append(f"section: missing required heading for {label!r}")

    seen = {}
    for i in heading_idx:
        heading = lines[i].strip()
        key = re.sub(r"\s+", " ", heading.lower())
        if key in seen:
            errors.append(f"section: duplicate heading {heading!r} at lines {seen[key]} and {i + 1}")
        else:
            seen[key] = i + 1

    for pos, start in enumerate(heading_idx):
        end = heading_idx[pos + 1] if pos + 1 < len(heading_idx) else len(lines)
        if not any(ln.strip() for ln in lines[start + 1:end]):
            errors.append(f"section: heading at line {start + 1} has no content")

    for lineno, line in enumerate(lines, 1):
        if EMOJI_RE.search(line):
            errors.append(f"line {lineno}: emoji is not allowed")
        m = PLACEHOLDER_RE.search(line)
        if m:
            errors.append(f"line {lineno}: placeholder {m.group(1)!r} left in file")

    base = path.parent
    checked = set()
    for match in PATH_RE.finditer(text):
        rel = match.group(0)
        if rel in checked:
            continue
        checked.add(rel)
        if not (base / rel).exists():
            warnings.append(f"reference: {rel} is mentioned but not found next to {path.name}")

    notes.append(f"{len(headings)} headings, {body_lines} body lines, description {len(desc)} chars")
    return errors, warnings, notes


def main(argv):
    args = [a for a in argv if a not in ("-q", "--quiet")]
    quiet = len(args) != len(argv)
    if any(a in ("-h", "--help") for a in args):
        print(__doc__.strip())
        return 0
    paths = [Path(a) for a in args] or [Path("SKILL.md")]
    for p in paths:
        if not p.is_file():
            print(f"{p}: error: file not found", file=sys.stderr)
            return 2

    failed = False
    for p in paths:
        errors, warnings, notes = lint(p)
        if errors:
            failed = True
            print(f"{p}: {len(errors)} error(s), {len(warnings)} warning(s)")
            for msg in errors:
                print(f"  error: {msg}")
        elif quiet:
            print(f"{p}: ok")
        else:
            print(f"{p}: ok - {notes[0]}")
        if not quiet:
            for msg in warnings:
                print(f"  warning: {msg}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
