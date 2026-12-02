#!/usr/bin/env python3
"""Validate market packs. Standard library only, no network.

Usage:
    python tools/validate.py markets/reference/gb.json [more.json ...]
    python tools/validate.py --all          # every pack under markets/

Exit code 0 = valid (warnings allowed), 1 = at least one error.

Two layers of checks:
  1. Structure: a small JSON Schema subset (type, required, properties,
     additionalProperties, enum, pattern, min/max, items, $ref) applied to
     schemas/market.schema.json.
  2. Meaning: rubric adds up to 100, provenance rules, dates, staleness,
     hidden characters and prompt-injection phrases in rule text.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from textsafety import scan  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = ROOT / "schemas" / "market.schema.json"
STALE_AFTER_DAYS = 183
MAX_FILE_BYTES = 256 * 1024

_TYPES = {
    "object": dict,
    "array": list,
    "string": str,
    "integer": int,
    "number": (int, float),
    "boolean": bool,
}


# --------------------------------------------------------------------------
# Layer 1: JSON Schema subset
# --------------------------------------------------------------------------
def _resolve(ref: str, root: dict) -> dict:
    if not ref.startswith("#/"):
        raise ValueError(f"only local $ref supported, got {ref!r}")
    node = root
    for part in ref[2:].split("/"):
        node = node[part]
    return node


def _type_ok(value, expected: str) -> bool:
    # bool is a subclass of int in Python; never accept it as a number.
    if expected in ("integer", "number") and isinstance(value, bool):
        return False
    return isinstance(value, _TYPES[expected])


def check_schema(value, schema: dict, root: dict, path: str = "$") -> list[str]:
    if "$ref" in schema:
        return check_schema(value, _resolve(schema["$ref"], root), root, path)

    errors: list[str] = []
    expected = schema.get("type")
    if expected and not _type_ok(value, expected):
        return [f"{path}: expected {expected}, got {type(value).__name__}"]

    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} is not one of {schema['enum']}")

    if isinstance(value, str):
        if "minLength" in schema and len(value) < schema["minLength"]:
            errors.append(f"{path}: shorter than {schema['minLength']} characters")
        if "maxLength" in schema and len(value) > schema["maxLength"]:
            errors.append(f"{path}: longer than {schema['maxLength']} characters")
        if "pattern" in schema and not re.search(schema["pattern"], value):
            errors.append(f"{path}: {value!r} does not match {schema['pattern']}")

    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: below minimum {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: above maximum {schema['maximum']}")

    if isinstance(value, list):
        if "minItems" in schema and len(value) < schema["minItems"]:
            errors.append(f"{path}: needs at least {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: more than {schema['maxItems']} items")
        if "items" in schema:
            for i, item in enumerate(value):
                errors += check_schema(item, schema["items"], root, f"{path}[{i}]")

    if isinstance(value, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in value:
                errors.append(f"{path}: missing required field '{key}'")
        if schema.get("additionalProperties") is False:
            for key in value:
                if key not in props:
                    errors.append(f"{path}: unknown field '{key}'")
        for key, sub in props.items():
            if key in value:
                errors += check_schema(value[key], sub, root, f"{path}.{key}")
    return errors


# --------------------------------------------------------------------------
# Layer 2: meaning
# --------------------------------------------------------------------------
def _parse_date(s: str) -> dt.date | None:
    try:
        return dt.date.fromisoformat(s)
    except (TypeError, ValueError):
        return None


def _iter_rules(pack: dict):
    for section, rules in pack.get("rules", {}).items():
        if isinstance(rules, list):
            for i, rule in enumerate(rules):
                if isinstance(rule, dict):
                    yield f"$.rules.{section}[{i}]", rule


def check_meaning(pack: dict, today: dt.date | None = None) -> tuple[list[str], list[str]]:
    today = today or dt.date.today()
    errors: list[str] = []
    warnings: list[str] = []

    weights = pack.get("rubric_weights", {})
    if isinstance(weights, dict) and weights:
        total = sum(v for v in weights.values() if isinstance(v, int) and not isinstance(v, bool))
        if total != 100:
            errors.append(f"$.rubric_weights: adds up to {total}, must be exactly 100")

    pid, country = pack.get("id", ""), pack.get("country", "")
    if isinstance(pid, str) and isinstance(country, str) and country:
        if not pid.startswith(country.lower()):
            errors.append(f"$.id: '{pid}' must start with the country code '{country.lower()}'")

    created, updated = _parse_date(pack.get("created")), _parse_date(pack.get("updated"))
    if pack.get("created") and not created:
        errors.append("$.created: not a real calendar date")
    if pack.get("updated") and not updated:
        errors.append("$.updated: not a real calendar date")
    if created and updated:
        if updated < created:
            errors.append("$.updated: earlier than created")
        if updated > today:
            errors.append("$.updated: in the future")
        elif (today - updated).days > STALE_AFTER_DAYS:
            warnings.append(f"pack last updated {updated}, over {STALE_AFTER_DAYS} days ago; re-check it")

    if pack.get("status") == "reference" and not pack.get("reviewed_by"):
        errors.append("$.status: 'reference' packs need a 'reviewed_by' name")

    counts = {"verified": 0, "researched": 0, "unverified": 0}
    for path, rule in _iter_rules(pack):
        level = rule.get("level")
        if level in counts:
            counts[level] += 1
        if level == "researched" and not rule.get("sources"):
            errors.append(f"{path}: 'researched' rules need at least one source URL")
        if level == "verified":
            if not rule.get("checked"):
                errors.append(f"{path}: 'verified' rules need a 'checked' date")
            if not pack.get("reviewed_by"):
                errors.append(f"{path}: 'verified' rules need the pack to name 'reviewed_by'")
        checked = _parse_date(rule.get("checked")) if rule.get("checked") else None
        if rule.get("checked") and not checked:
            errors.append(f"{path}.checked: not a real calendar date")
        elif checked and checked > today:
            errors.append(f"{path}.checked: in the future")
        for finding in scan(rule.get("text", "")):
            errors.append(f"{path}.text: {finding.kind} ({finding.detail})")

    # Free-text top-level fields can also carry hidden text.
    for key in ("country_name", "region", "role", "industry", "reviewed_by"):
        val = pack.get(key)
        if isinstance(val, str):
            for finding in scan(val):
                errors.append(f"$.{key}: {finding.kind} ({finding.detail})")

    total_rules = sum(counts.values())
    if total_rules and counts["unverified"] / total_rules > 0.5:
        warnings.append(
            f"{counts['unverified']} of {total_rules} rules are unverified; "
            "skills will ask the user to confirm them"
        )
    return errors, warnings


# --------------------------------------------------------------------------
# Entry points
# --------------------------------------------------------------------------
def load_schema() -> dict:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def validate_pack(pack, schema: dict | None = None, today: dt.date | None = None):
    """Return (errors, warnings) for an already-parsed pack."""
    schema = schema or load_schema()
    errors = check_schema(pack, schema, schema)
    if isinstance(pack, dict):
        meaning_errors, warnings = check_meaning(pack, today)
        errors += meaning_errors
    else:
        warnings = []
    return errors, warnings


def validate_file(path: Path, schema: dict | None = None):
    if path.stat().st_size > MAX_FILE_BYTES:
        return [f"{path}: larger than {MAX_FILE_BYTES // 1024} KB, refusing to parse"], []
    try:
        pack = json.loads(path.read_text(encoding="utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        return [f"{path}: not valid UTF-8 JSON ({exc})"], []
    return validate_pack(pack, schema)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate career-skills market packs.")
    parser.add_argument("files", nargs="*", type=Path)
    parser.add_argument("--all", action="store_true", help="validate every pack under markets/")
    args = parser.parse_args(argv)

    files = list(args.files)
    if args.all:
        files += sorted((ROOT / "markets").rglob("*.json"))
    if not files:
        parser.error("give at least one file, or --all")

    schema = load_schema()
    failed = False
    for f in files:
        errors, warnings = validate_file(f, schema)
        status = "FAIL" if errors else "ok"
        print(f"[{status}] {f}")
        for e in errors:
            print(f"    error:   {e}")
        for w in warnings:
            print(f"    warning: {w}")
        failed |= bool(errors)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
