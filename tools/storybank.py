#!/usr/bin/env python3
"""Parse and validate a story bank. Standard library only, no network.

Usage:
    python tools/storybank.py ~/.career-skills/story-bank.md

The story bank is the user's single source of facts. See
templates/story-bank.template.md for the format.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textsafety import scan  # noqa: E402

REQUIRED = ("what", "result", "when", "where")
KNOWN = set(REQUIRED) | {"proof", "can_share", "tags"}
SHARE_VALUES = {"yes", "no", "anonymised"}
MAX_FILE_BYTES = 512 * 1024

_HEADING = re.compile(r"^##\s+(S-\d{3})\s*:\s*(.+?)\s*$")
_BAD_HEADING = re.compile(r"^##\s+S-")
_FIELD = re.compile(r"^\s*[-*]\s+([a-z_]+)\s*:\s*(.*?)\s*$")
_WHEN = re.compile(r"^\d{4}(-(0[1-9]|1[0-2]))?$")


@dataclass
class Story:
    id: str
    title: str
    line: int
    fields: dict[str, str] = field(default_factory=dict)

    @property
    def can_share(self) -> str:
        return self.fields.get("can_share", "anonymised").lower()

    @property
    def tags(self) -> list[str]:
        raw = self.fields.get("tags", "")
        return [t.strip().lower() for t in raw.split(",") if t.strip()]


def parse(text: str) -> tuple[list[Story], list[str]]:
    """Return (stories, errors). Text outside story sections is ignored."""
    stories: list[Story] = []
    errors: list[str] = []
    current: Story | None = None
    for n, line in enumerate(text.splitlines(), start=1):
        m = _HEADING.match(line)
        if m:
            current = Story(id=m.group(1), title=m.group(2), line=n)
            stories.append(current)
            continue
        if _BAD_HEADING.match(line):
            errors.append(f"line {n}: story heading must look like '## S-001: Title'")
            current = None
            continue
        if line.startswith("#"):
            current = None  # any other heading ends the current story
            continue
        if current is None:
            continue
        fm = _FIELD.match(line)
        if fm:
            key, value = fm.group(1), fm.group(2)
            if key in current.fields:
                errors.append(f"line {n}: {current.id} repeats field '{key}'")
            current.fields[key] = value
    return stories, errors


def validate(text: str) -> tuple[list[Story], list[str], list[str]]:
    """Return (stories, errors, warnings)."""
    stories, errors = parse(text)
    warnings: list[str] = []

    for finding in scan(text):
        errors.append(f"{finding.kind} at character {finding.position}: {finding.detail}")

    seen: dict[str, int] = {}
    for s in stories:
        where = f"{s.id} (line {s.line})"
        if s.id in seen:
            errors.append(f"{where}: duplicate ID, first used on line {seen[s.id]}")
        seen.setdefault(s.id, s.line)
        for key in REQUIRED:
            if not s.fields.get(key):
                errors.append(f"{where}: missing '{key}'")
        for key in s.fields:
            if key not in KNOWN:
                warnings.append(f"{where}: unknown field '{key}' will be ignored")
        when = s.fields.get("when", "")
        if when and not _WHEN.match(when):
            errors.append(f"{where}: 'when' must be YYYY or YYYY-MM, got {when!r}")
        if s.can_share not in SHARE_VALUES:
            errors.append(f"{where}: 'can_share' must be one of {sorted(SHARE_VALUES)}")
        result = s.fields.get("result", "")
        if result and not re.search(r"\d", result):
            warnings.append(f"{where}: result has no number; a measurable result is stronger")

    if not stories:
        errors.append("no stories found; headings must look like '## S-001: Title'")
    return stories, errors, warnings


def load(path: Path) -> str:
    if path.stat().st_size > MAX_FILE_BYTES:
        raise ValueError(f"{path} is larger than {MAX_FILE_BYTES // 1024} KB")
    return path.read_text(encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate a career-skills story bank.")
    parser.add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        stories, errors, warnings = validate(load(args.file))
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"[FAIL] {args.file}: {exc}")
        return 1
    print(f"[{'FAIL' if errors else 'ok'}] {args.file}: {len(stories)} stories")
    for e in errors:
        print(f"    error:   {e}")
    for w in warnings:
        print(f"    warning: {w}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
