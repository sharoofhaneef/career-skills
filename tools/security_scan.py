#!/usr/bin/env python3
"""Repository security scan. Standard library only, no network.

Usage:
    python tools/security_scan.py            # scan the whole repo
    python tools/security_scan.py PATH ...   # scan specific files or folders

Fails (exit 1) when it finds:
  - Python in tools/ or skills/ that imports a network or process library,
    or calls eval/exec/compile/__import__ or os.system/os.popen
  - invisible, bidi or control characters in any text file
  - prompt-injection phrases in skill instructions or market packs
  - strings that look like API keys, tokens or private keys

tests/fixtures/ is skipped for text checks because it holds deliberate
attack samples used by the test suite.
"""
from __future__ import annotations

import argparse
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textsafety import find_hidden_chars, find_injection  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent

TEXT_SUFFIXES = {".md", ".json", ".py", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini", ""}
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", ".ruff_cache", ".pytest_cache"}
FIXTURE_DIR = Path("tests") / "fixtures"
CODE_DIRS = ("tools", "skills")
INJECTION_DIRS = ("skills", "markets")

BANNED_MODULES = {
    "socket", "ssl", "http", "urllib", "urllib2", "urllib3", "ftplib", "smtplib",
    "poplib", "imaplib", "telnetlib", "xmlrpc", "requests", "httpx", "aiohttp",
    "websocket", "websockets", "subprocess", "multiprocessing", "ctypes", "pty",
}
BANNED_CALLS = {"eval", "exec", "compile", "__import__"}
BANNED_OS_ATTRS = {"system", "popen", "spawnl", "spawnv", "execv", "execl", "startfile"}

SECRET_PATTERNS = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("AWS access key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("OpenAI-style key", re.compile(r"\bsk-[A-Za-z0-9]{32,}\b")),
    ("Slack token", re.compile(r"\bxox[abpors]-[A-Za-z0-9-]{10,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_-]{35}\b")),
]


def _rel(path: Path) -> Path:
    try:
        return path.resolve().relative_to(ROOT)
    except ValueError:
        return path


def _iter_files(targets: list[Path]):
    for t in targets:
        if t.is_file():
            yield t
        elif t.is_dir():
            for p in sorted(t.rglob("*")):
                if p.is_file() and not (set(p.relative_to(t).parts) & SKIP_DIRS):
                    yield p


def check_python(path: Path, source: str) -> list[str]:
    """AST check for network, process and dynamic-code use."""
    problems: list[str] = []
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        return [f"{path}: cannot parse Python ({exc.msg}, line {exc.lineno})"]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in BANNED_MODULES:
                    problems.append(f"{path}:{node.lineno}: imports '{alias.name}' (network/process access not allowed)")
        elif isinstance(node, ast.ImportFrom) and node.module:
            top = node.module.split(".")[0]
            if top in BANNED_MODULES:
                problems.append(f"{path}:{node.lineno}: imports from '{node.module}' (network/process access not allowed)")
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Name) and fn.id in BANNED_CALLS:
                problems.append(f"{path}:{node.lineno}: calls {fn.id}() (dynamic code not allowed)")
            elif (isinstance(fn, ast.Attribute) and fn.attr in BANNED_OS_ATTRS
                  and isinstance(fn.value, ast.Name) and fn.value.id == "os"):
                problems.append(f"{path}:{node.lineno}: calls os.{fn.attr}() (process access not allowed)")
    return problems


def scan_file(path: Path) -> list[str]:
    rel = _rel(path)
    if path.suffix.lower() not in TEXT_SUFFIXES:
        return []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [f"{rel}: not valid UTF-8"]

    problems: list[str] = []
    in_fixtures = rel.parts[:2] == FIXTURE_DIR.parts

    if not in_fixtures:
        for f in find_hidden_chars(text):
            line = text.count("\n", 0, f.position) + 1
            problems.append(f"{rel}:{line}: {f.kind} {f.detail}")
        for label, rx in SECRET_PATTERNS:
            for m in rx.finditer(text):
                line = text.count("\n", 0, m.start()) + 1
                problems.append(f"{rel}:{line}: looks like a {label}")
        if rel.parts and rel.parts[0] in INJECTION_DIRS:
            for f in find_injection(text):
                line = text.count("\n", 0, f.position) + 1
                problems.append(f"{rel}:{line}: prompt-injection phrase {f.detail!r}")

    if path.suffix == ".py" and rel.parts and rel.parts[0] in CODE_DIRS:
        problems += check_python(rel, text)
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Security scan for career-skills.")
    parser.add_argument("paths", nargs="*", type=Path)
    args = parser.parse_args(argv)
    targets = args.paths or [ROOT]

    problems: list[str] = []
    count = 0
    for f in _iter_files(targets):
        count += 1
        problems += scan_file(f)

    for p in problems:
        print(f"  {p}")
    print(f"[{'FAIL' if problems else 'ok'}] scanned {count} files, {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
