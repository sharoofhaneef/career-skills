"""Shared test helpers. Puts tools/ on the import path."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

REFERENCE_PACK = ROOT / "markets" / "reference" / "gb-ai-automation-freelance.json"

# Attack samples are built from code points, so no invisible characters
# are stored in the repository itself.
ZWSP = chr(0x200B)
RLO = chr(0x202E)
TAG_A = chr(0xE0041)


def load_pack() -> dict:
    return copy.deepcopy(json.loads(REFERENCE_PACK.read_text(encoding="utf-8")))
