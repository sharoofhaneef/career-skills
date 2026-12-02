#!/usr/bin/env python3
"""Flag numbers in a draft that the story bank does not back up.

Usage:
    python tools/factcheck.py draft.txt ~/.career-skills/story-bank.md

Every figure in a draft (percentages, money, multipliers, counts, years) must
appear in at least one story. Anything else is printed as NEEDS RECEIPT and
the exit code is 1. Standard library only, no network.

This is a backstop for the skills' own rule, not a replacement for reading
the draft: it checks numbers, not wording.
"""
from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import storybank  # noqa: E402

_NUMBER = re.compile(
    r"(?P<cur>[£$€₹])?\s?"
    r"(?P<num>\d{1,3}(?:,\d{3})+|\d+)(?:\.(?P<dec>\d+))?"
    r"\s?(?P<suf>%|x\b|k\b|m\b|bn\b|lpa\b|lakh\b|crore\b|cr\b)?",
    re.IGNORECASE,
)
_LIST_MARKER = re.compile(r"^\s*\d+[.)]\s")


@dataclass(frozen=True)
class Figure:
    raw: str
    key: str  # normalised form used for comparison
    line: int


def _normalise(m: re.Match) -> str:
    num = m.group("num").replace(",", "")
    dec = (m.group("dec") or "").rstrip("0")
    value = f"{int(num)}.{dec}" if dec else str(int(num))
    suf = (m.group("suf") or "").lower()
    suf = {"cr": "crore"}.get(suf, suf)
    return value + suf


def figures(text: str) -> list[Figure]:
    out: list[Figure] = []
    for n, line in enumerate(text.splitlines(), start=1):
        body = _LIST_MARKER.sub(" ", line, count=1)  # "1. " is numbering, not a claim
        for m in _NUMBER.finditer(body):
            # Skip digits that are part of a word or ID, e.g. "S-001", "H2", "v3".
            start = m.start("num")
            if start > 0 and (body[start - 1].isalpha() or body[start - 1] == "-"):
                continue
            out.append(Figure(m.group(0).strip(), _normalise(m), n))
    return out


def unbacked(draft: str, bank_text: str) -> list[Figure]:
    """Figures in `draft` that appear in no story's fields."""
    stories, _ = storybank.parse(bank_text)
    allowed: set[str] = set()
    for s in stories:
        for value in s.fields.values():
            allowed.update(f.key for f in figures(value))
    return [f for f in figures(draft) if f.key not in allowed]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Find unbacked numbers in a draft.")
    parser.add_argument("draft", type=Path)
    parser.add_argument("story_bank", type=Path)
    args = parser.parse_args(argv)
    try:
        draft = args.draft.read_text(encoding="utf-8")
        bank = storybank.load(args.story_bank)
    except (OSError, UnicodeDecodeError, ValueError) as exc:
        print(f"error: {exc}")
        return 2
    missing = unbacked(draft, bank)
    if not missing:
        print("ok: every figure in the draft is backed by the story bank")
        return 0
    for f in missing:
        print(f"NEEDS RECEIPT  line {f.line}: {f.raw}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
