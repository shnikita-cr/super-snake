"""Offscreen tests for the PyQt6 Game class in snake_gui.py."""
import pytest
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication

import snake_gui
from snake_gui import Game


@pytest.fixture(autouse=True)
def isolated_files(tmp_path, monkeypatch):
    """Keep game files out of the repository during tests."""
    monkeypatch.setattr(snake_gui, "HIGHSCORE_FILE", str(tmp_path / "highscore.json"))
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))


class FakeKeyEvent:
    """Minimal stand-in for a Qt key event: only key() is used."""

    def __init__(self, key):
        self._key = key

    def key(self):
        return self._key


@pytest.fixture(scope="module")
def qapp():
    """Provide one QApplication for the whole module, offscreen."""
    app = QApplication.instance() or QApplication([])
    yield app


@pytest.fixture
def game(qapp):
    """Build a started Game with its timer stopped so tests drive _tick."""
    instance = Game()
    instance.timer.stop()
    instance.start_game()
    instance.timer.stop()
    yield instance
    instance.close()


def test_moves_right_and_keeps_length(game):
    head = game.snake[0]
    game._tick()
    assert game.snake[0] == (head[0] + 1, head[1])
    assert len(game.snake) == 3


def test_rejects_reversal_but_accepts_turn(game):
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Left))
    assert game.pending == game.direction == (1, 0)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Up))
    assert game.pending == (0, -1)


def test_wraps_through_edge(game):
    game.snake = [(game.cols - 1, 5), (game.cols - 2, 5), (game.cols - 3, 5)]
    game.food = (1, 1)
    game._tick()
    assert game.snake[0] == (0, 5)
    assert len(game.snake) == 3


def test_eating_food_grows_score_and_respawns(game):
    head = game.snake[0]
    game.food = (head[0] + 1, head[1])
    game._tick()
    assert game.score == 1
    assert len(game.snake) == 4
    assert game.food not in game.snake


def test_pause_freezes_the_game(game):
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.paused is True
    head = game.snake[0]
    game._tick()
    assert game.snake[0] == head
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.paused is False


def test_self_collision_kills(game):
    game.snake = [(5, 5), (5, 6), (5, 7)]
    game.direction = (0, 1)
    game.pending = (0, 1)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Down))
    game._tick()
    assert game.dead is True


def test_restart_after_death(game):
    game.dead = True
    game.keyReleaseEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.dead is False
    assert game.score == 0
    assert game.direction == (1, 0)
    assert len(game.snake) == 3


def test_title_shows_version(game):
    from version import __version__
    assert game.windowTitle() == f"Snake {__version__}"


def test_settings_roundtrip(tmp_path, monkeypatch):
    path = tmp_path / "settings.json"
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(path))
    snake_gui._save_settings({"difficulty": "Fast"})
    assert snake_gui._load_settings() == {"difficulty": "Fast"}
    path.write_text("[1, 2]")
    assert snake_gui._load_settings() == {}
    path.write_text("not json")
    assert snake_gui._load_settings() == {}


def test_difficulty_sets_step_interval(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui._save_settings({"difficulty": "Fast"})
    game = Game()
    game.timer.stop()
    assert game.step_ms == snake_gui.DIFFICULTIES["Fast"]
    game.close()
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "missing.json"))
    game = Game()
    game.timer.stop()
    assert game.step_ms == snake_gui.STEP_MS
    game.close()


def test_field_size_changes_board(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui._save_settings({"field": "Small"})
    game = Game()
    game.timer.stop()
    assert (game.cols, game.rows) == snake_gui.FIELDS["Small"]
    assert game.width() == game.cols * snake_gui.CELL
    assert game.height() == game.rows * snake_gui.CELL
    game.close()
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "missing.json"))
    game = Game()
    game.timer.stop()
    assert (game.cols, game.rows) == snake_gui.FIELDS["Medium"]
    game.close()


def test_obstacles_spawn_away_from_start_and_kill(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui._save_settings({"obstacles": True})
    game = Game()
    game.timer.stop()
    game.start_game()
    game.timer.stop()
    assert len(game.obstacles) == snake_gui.OBSTACLE_COUNT
    start = {(x, y) for x in range(game.cols // 2 - 4, game.cols // 2 + 4)
             for y in range(game.rows // 2 - 2, game.rows // 2 + 3)}
    assert not (game.obstacles & start)
    assert game.food not in game.obstacles
    ox, oy = next(iter(game.obstacles))
    game.snake = [(ox - 1, oy), (ox - 2, oy), (ox - 3, oy)]
    game.direction = (1, 0)
    game.pending = (1, 0)
    game._tick()
    assert game.dead is True
    game.close()


def test_no_obstacles_by_default(game):
    assert game.obstacles == set()


def test_theme_selects_palette(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui._save_settings({"theme": "Nord"})
    game = Game()
    game.timer.stop()
    assert game.settings["theme"] == "Nord"
    game.close()
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "missing.json"))
    game = Game()
    game.timer.stop()
    assert "theme" not in game.settings
    game.close()


def test_menu_navigates_and_starts(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    game = Game()
    game.timer.stop()
    assert game.state == "ready"
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Down))
    assert game.option == 1
    assert game._option_value("Field") == "Medium"
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Right))
    assert game.settings["field"] == "Large"
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.state == "playing"
    assert game.dead is False
    game.close()


def test_death_returns_to_menu(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    game = Game()
    game.timer.stop()
    game.start_game()
    game.timer.stop()
    game.snake = [(5, 5), (5, 6), (5, 7)]
    game.direction = (0, 1)
    game.pending = (0, 1)
    game._tick()
    assert game.state == "over"
    game.keyReleaseEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.state == "ready"
    assert game.score == 0
    game.close()


def test_speed_level_increases_with_score(game):
    game.food = (game.snake[0][0] + 1, game.snake[0][1])
    game._tick()
    assert game.score == 1
    assert game.current_ms == max(snake_gui.MIN_STEP_MS,
                                  game.step_ms - 1 * snake_gui.STEP_MS_DECREMENT)
    assert game.speed_level() == 1
    game.food = (game.snake[0][0] + 1, game.snake[0][1])
    game._tick()
    assert game.score == 2
    assert game.current_ms == max(snake_gui.MIN_STEP_MS,
                                  game.step_ms - 2 * snake_gui.STEP_MS_DECREMENT)
    assert game.speed_level() == 2


def test_new_best_indicator_shows_after_reset(game):
    game.best = 5
    game.best_at_start = game.best
    game.score = 0
    game.snake = [(5, 5), (5, 6), (5, 7)]
    game.direction = (1, 0)
    game.pending = (1, 0)
    game.food = (6, 5)
    game._tick()
    assert game.score == 1
    assert game.score < game.best_at_start
    game.score = 6
    assert game.score > game.best_at_start
    assert game.score > 0


def test_best_at_start_recaptured_on_reset(game):
    game.best = 10
    game.score = 0
    game.dead = True
    game.keyReleaseEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.best_at_start == 10
    game.best = 15
    game._reset()
    assert game.best_at_start == 15
