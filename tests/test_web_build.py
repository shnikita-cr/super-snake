"""Checks for the pygbag staging script and the web edition menu."""
import asyncio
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


async def _sleep_once(_delay):
    """Stop the game loop after one frame."""
    raise RuntimeError("frame completed")


def test_q_key_returns_to_menu_without_closing_browser(monkeypatch):
    game = MagicMock()
    game.state = "playing"
    game.engine.dead = False
    game.next_step_ms = 100
    game.clock.tick.return_value = 0
    game.settings = {"muted": False, "theme": "Dark"}
    events = [MagicMock(type=web.pygame.KEYDOWN, key=web.pygame.K_q)]
    monkeypatch.setattr(web.pygame, "event", MagicMock(get=lambda: events))
    monkeypatch.setattr(web.pygame, "display", MagicMock())
    monkeypatch.setattr(web.asyncio, "sleep", _sleep_once)

    async def run_frame():
        with pytest.raises(RuntimeError, match="frame completed"):
            await web.Game.run(game)

    asyncio.run(run_frame())
    assert game.state == "menu"
    game.quit.assert_not_called()


@pytest.mark.parametrize("state", ["menu", "playing", "over"])
def test_q_key_returns_to_menu_from_any_state(monkeypatch, state):
    game = MagicMock()
    game.state = state
    game.engine.dead = state == "over"
    game.next_step_ms = 100
    game.clock.tick.return_value = 0
    game.settings = {"muted": False, "theme": "Dark"}
    events = [MagicMock(type=web.pygame.KEYDOWN, key=web.pygame.K_q)]
    monkeypatch.setattr(web.pygame, "event", MagicMock(get=lambda: events))
    monkeypatch.setattr(web.pygame, "display", MagicMock())
    monkeypatch.setattr(web.asyncio, "sleep", _sleep_once)

    async def run_frame():
        with pytest.raises(RuntimeError, match="frame completed"):
            await web.Game.run(game)

    asyncio.run(run_frame())
    assert game.state == "menu"
    game.quit.assert_not_called()


def test_m_key_toggles_muted_and_preserves_browser_loop(monkeypatch):
    game = MagicMock()
    game.state = "playing"
    game.engine.dead = False
    game.next_step_ms = 100
    game.clock.tick.return_value = 0
    game.settings = {"muted": False}
    events = [MagicMock(type=web.pygame.KEYDOWN, key=web.pygame.K_m)]
    monkeypatch.setattr(web.pygame, "event", MagicMock(get=lambda: events))
    monkeypatch.setattr(web.pygame, "display", MagicMock())
    monkeypatch.setattr(web.asyncio, "sleep", _sleep_once)

    async def run_frame():
        with pytest.raises(RuntimeError, match="frame completed"):
            await web.Game.run(game)

    asyncio.run(run_frame())
    assert game.settings["muted"] is True
    game.quit.assert_not_called()


def test_eat_and_death_events_play_sounds(monkeypatch):
    game = MagicMock()
    game.state = "playing"
    game.next_step_ms = 0
    game.engine.current_ms = 100
    game.engine.tick.side_effect = ["eat", "death"]
    game.clock.tick.side_effect = [100, 0]
    monkeypatch.setattr(web.pygame, "event", MagicMock(get=list))
    monkeypatch.setattr(web.pygame, "display", MagicMock())
    monkeypatch.setattr(web.asyncio, "sleep", _sleep_once)

    async def run_frames():
        with pytest.raises(RuntimeError, match="frame completed"):
            await web.Game.run(game)

    asyncio.run(run_frames())
    game._play_sound.assert_any_call("eat")
    game._play_sound.assert_any_call("death")
    game._record.assert_called_once_with()


def test_muted_setting_prevents_sound_playback(monkeypatch):
    game = MagicMock()
    game.settings = {"muted": True}
    monkeypatch.setattr(web, "_tone", lambda *_args: MagicMock())
    web.Game._play_sound(game, "eat")
    game.eat_sound.play.assert_not_called()


def test_web_tick_uses_engine_interval(monkeypatch):
    game = MagicMock()
    game.state = "playing"
    game.next_step_ms = 0
    game.engine.current_ms = 100
    game.clock.tick.return_value = 50
    monkeypatch.setattr(web.pygame, "event", MagicMock())
    monkeypatch.setattr(web.pygame, "display", MagicMock())
    monkeypatch.setattr(web.asyncio, "sleep", _sleep_once)

    async def run_frame():
        with pytest.raises(RuntimeError, match="frame completed"):
            await web.Game.run(game)

    asyncio.run(run_frame())
    game.engine.tick.assert_called_once_with()


def test_steer_single_player_uses_wasd_and_arrows():
    game = MagicMock()
    game.engine.two_player = False
    web.Game._steer(game, web.pygame.K_w)
    game.engine.steer.assert_called_once_with((0, -1))
    web.Game._steer(game, web.pygame.K_UP)
    game.engine.steer.assert_called_with((0, -1))


def test_steer_two_player_separates_players():
    game = MagicMock()
    game.engine.two_player = True
    web.Game._steer(game, web.pygame.K_w)
    game.engine.steer.assert_called_once_with((0, -1))
    web.Game._steer(game, web.pygame.K_UP)
    game.engine.steer2.assert_called_once_with((0, -1))
    game.engine.steer.assert_called_once_with((0, -1))


def test_shade_matches_legacy_boundaries():
    base = web.pygame.Color("#808080")

    assert web._shade(base, 0) == base
    assert web._shade(base, -127) == base
    assert web._shade(base, -128) == web.pygame.Color(127, 127, 127)
    assert web._shade(base, -255) == web.pygame.Color(0, 0, 0)
    assert web._shade(base, 128) == web.pygame.Color(129, 129, 129)
    assert web._shade(base, 254) == web.pygame.Color(255, 255, 255)
    assert web._shade(base, 255) == web.pygame.Color(255, 255, 255)


def test_draw_3d_uses_block_helpers(monkeypatch):
    game = MagicMock()
    game.settings = {"view_3d": True, "theme": "Mocha"}
    game.best = 0
    game.engine.cols = 30
    game.engine.rows = 20
    game.engine.obstacles = set()
    game.engine.food = (5, 5)
    game.engine.bonus = None
    game.engine.snake = [(10, 10), (9, 10)]
    game.engine.score = 0
    game.engine.score2 = 0
    game.engine.two_player = False
    game.screen.get_width.return_value = 600
    game.screen.get_height.return_value = 400
    monkeypatch.setattr(web.pygame, "draw", MagicMock())
    monkeypatch.setattr(web.pygame, "Color", lambda c: MagicMock())
    web.Game._draw(game)
    game._draw_board_3d.assert_called_once()
    game._draw_board_2d.assert_not_called()
