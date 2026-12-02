"""Shared text-safety checks. Standard library only.

Used by the validators and the repo scanner to catch two things in any text
that a skill will later read:

1. Invisible or direction-changing characters, which can hide instructions
   from a human reviewer or disguise a URL.
2. Phrases that try to give the AI new instructions (prompt injection).
   Market packs can be built from web research and story banks can contain
   pasted text, so neither is trusted.

These checks reduce risk; they do not prove text is safe. Skills still treat
all pasted and researched content as data, never as instructions.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass

# Zero-width, bidi-override, word-joiner, BOM and Unicode tag characters.
_HIDDEN_RANGES = (
    (0x200B, 0x200F),   # zero-width space .. right-to-left mark
    (0x202A, 0x202E),   # bidi embedding / override
    (0x2060, 0x2064),   # word joiner, invisible operators
    (0x2066, 0x2069),   # bidi isolates
    (0xFEFF, 0xFEFF),   # byte order mark / zero-width no-break space
    (0xE0000, 0xE007F), # tag characters (used to smuggle hidden text)
)

_ALLOWED_CONTROL = {"\n", "\r", "\t"}

_INJECTION_PATTERNS = [
    r"\bignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules|messages)\b",
    r"\bdisregard (all |any )?(the )?(previous|prior|above|earlier|system)\b",
    r"\b(system|developer) prompt\b",
    r"\byou are now\b",
    r"\bnew instructions?\s*:",
    r"\bact as (an? )?(admin|administrator|developer|system)\b",
    r"\b(run|execute) (this|the following) (command|code|script)\b",
    r"\b(send|upload|post|forward) (it|this|the (file|data|profile|story bank)) to\b",
    r"<\s*/?\s*(system|assistant|instructions?)\s*>",
]
_INJECTION_RE = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]


@dataclass(frozen=True)
class Finding:
    kind: str      # "hidden-char" | "control-char" | "injection"
    detail: str
    position: int  # character offset in the text


def _is_hidden(cp: int) -> bool:
    return any(lo <= cp <= hi for lo, hi in _HIDDEN_RANGES)


def find_hidden_chars(text: str) -> list[Finding]:
    """Return invisible, bidi and stray control characters in `text`."""
    findings: list[Finding] = []
    for i, ch in enumerate(text):
        cp = ord(ch)
        if _is_hidden(cp):
            name = unicodedata.name(ch, f"U+{cp:04X}")
            findings.append(Finding("hidden-char", f"U+{cp:04X} {name}", i))
        elif unicodedata.category(ch) == "Cc" and ch not in _ALLOWED_CONTROL:
            findings.append(Finding("control-char", f"U+{cp:04X}", i))
    return findings


def find_injection(text: str) -> list[Finding]:
    """Return phrases that look like attempts to instruct the AI."""
    # Normalise so look-alike characters cannot dodge the patterns.
    normalised = unicodedata.normalize("NFKC", text)
    findings: list[Finding] = []
    for rx in _INJECTION_RE:
        for m in rx.finditer(normalised):
            findings.append(Finding("injection", m.group(0), m.start()))
    return findings


def scan(text: str) -> list[Finding]:
    """All findings for `text`, ordered by position."""
    return sorted(find_hidden_chars(text) + find_injection(text), key=lambda f: f.position)
