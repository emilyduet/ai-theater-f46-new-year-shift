"""Digital-employee skill runtime: RAG over knowledge/*.md + Claude CLI / Codex CLI brain."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def config():
    return json.loads((ROOT / "employee.json").read_text(encoding="utf-8"))
