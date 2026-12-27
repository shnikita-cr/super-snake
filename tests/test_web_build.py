"""Checks for the pygbag staging script and the web edition menu."""
import sys
from pathlib import Path
from unittest.mock import MagicMock

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".github"))
sys.path.insert(0, str(ROOT / "src"))

import web_build

pytest.importorskip("pygame", reason="web tests need pygame-ce")

from snake import web


def test_stage_rewrites_relative_imports(tmp_path, monkeypatch):
    web_build.WEB = tmp_path / "web"
    web_build.stage()
    for module in ("main.py", "engine_core.py", "engine_data.py"):
        text = (web_build.WEB / module).read_text(encoding="utf-8")
        assert "from ." not in text


def test_menu_players_roundtrip():
    game = MagicMock()
    game.settings = {"two_player": False}
    menu = web.Menu(game)
    assert menu.value("Players") == "One"
    menu.set_value("Players", "Two")
    assert game.settings["two_player"] is True
    assert menu.value("Players") == "Two"


def test_menu_view_roundtrip():
    game = MagicMock()
    game.settings = {"view_3d": False}
    menu = web.Menu(game)
    assert menu.value("View") == "2D"
    menu.set_value("View", "3D")
    assert game.settings["view_3d"] is True
    assert menu.value("View") == "3D"


def test_menu_obstacles_roundtrip():
    game = MagicMock()
    game.settings = {"obstacles": False}
    menu = web.Menu(game)
    assert menu.value("Obstacles") == "Off"
    menu.set_value("Obstacles", "On")
    assert game.settings["obstacles"] is True
    assert menu.value("Obstacles") == "On"