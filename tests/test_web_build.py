"""Checks for the pygbag staging script."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".github"))

import web_build


def test_stage_rewrites_relative_imports(tmp_path, monkeypatch):
    web_build.WEB = tmp_path / "web"
    web_build.stage()
    for module in ("main.py", "engine_core.py", "engine_data.py"):
        text = (web_build.WEB / module).read_text(encoding="utf-8")
        assert "from ." not in text