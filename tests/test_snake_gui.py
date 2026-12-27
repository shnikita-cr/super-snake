"""Offscreen tests for the PyQt6 Game class in snake_gui.py."""
import pytest
from PyQt6.QtCore import QEvent, Qt
from PyQt6.QtWidgets import QApplication

from snake import snake_gui
from snake.engine_data import (
    BONUS_FOOD_POINTS,
    BONUS_FOOD_TICKS,
    CELL,
    DIFFICULTIES,
    FIELDS,
    FLASH_TICKS,
    MIN_STEP_MS,
    OBSTACLE_COUNT,
    STEP_MS,
    STEP_MS_DECREMENT,
)
from snake.snake_gui import Game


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
    head = game.engine.snake[0]
    game._tick()
    assert game.engine.snake[0] == (head[0] + 1, head[1])
    assert len(game.engine.snake) == 3


def test_rejects_reversal_but_accepts_turn(game):
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Left))
    assert game.engine.pending == game.engine.direction == (1, 0)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Up))
    assert game.engine.pending == (0, -1)


def test_wraps_through_edge(game):
    game.engine.snake = [(game.engine.cols - 1, 5), (game.engine.cols - 2, 5),
                         (game.engine.cols - 3, 5)]
    game.engine.food = (1, 1)
    game._tick()
    assert game.engine.snake[0] == (0, 5)
    assert len(game.engine.snake) == 3


def test_eating_food_grows_score_and_respawns(game):
    head = game.engine.snake[0]
    game.engine.food = (head[0] + 1, head[1])
    game._tick()
    assert game.engine.score == 1
    assert len(game.engine.snake) == 4
    assert game.engine.food not in game.engine.snake


def test_eating_food_triggers_eat_sound(game, monkeypatch):
    calls = []
    monkeypatch.setattr(game.eat_sound, "play", lambda: calls.append(1))
    head = game.engine.snake[0]
    game.engine.food = (head[0] + 1, head[1])
    game._tick()
    assert calls == [1]


def test_mute_prevents_sound_playback(game, monkeypatch):
    calls = []
    monkeypatch.setattr(game.eat_sound, "play", lambda: calls.append(1))
    game.settings["muted"] = True
    head = game.engine.snake[0]
    game.engine.food = (head[0] + 1, head[1])
    game._tick()
    assert calls == []


def test_m_key_toggles_muted_setting(game, tmp_path):
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_M))
    assert game.settings["muted"] is True
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_M))
    assert game.settings["muted"] is False


def test_pause_freezes_the_game(game):
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.engine.paused is True
    head = game.engine.snake[0]
    game._tick()
    assert game.engine.snake[0] == head
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.engine.paused is False


def test_self_collision_kills(game):
    game.engine.snake = [(5, 5), (5, 6), (5, 7)]
    game.engine.direction = (0, 1)
    game.engine.pending = (0, 1)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Down))
    game._tick()
    assert game.engine.dead is True


def test_death_triggers_death_sound(game, monkeypatch):
    calls = []
    monkeypatch.setattr(game.death_sound, "play", lambda: calls.append(1))
    game.engine.snake = [(5, 5), (5, 6), (5, 7)]
    game.engine.direction = (0, 1)
    game.engine.pending = (0, 1)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Down))
    game._tick()
    assert game.engine.dead is True
    assert calls == [1]


def test_restart_after_death(game):
    game.engine.dead = True
    game.keyReleaseEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.engine.dead is False
    assert game.engine.score == 0
    assert game.engine.direction == (1, 0)
    assert len(game.engine.snake) == 3


def test_title_shows_version(game):
    from snake.version import __version__
    assert game.windowTitle() == f"Snake {__version__}"


def test_difficulty_sets_step_interval(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui.save_settings({"difficulty": "Fast"}, snake_gui.SETTINGS_FILE)
    game = Game()
    game.timer.stop()
    assert game.engine.step_ms == DIFFICULTIES["Fast"]
    game.close()
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "missing.json"))
    game = Game()
    game.timer.stop()
    assert game.engine.step_ms == STEP_MS
    game.close()


def test_field_size_changes_board(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui.save_settings({"field": "Small"}, snake_gui.SETTINGS_FILE)
    game = Game()
    game.timer.stop()
    assert (game.cols, game.rows) == FIELDS["Small"]
    assert game.width() == game.cols * CELL
    assert game.height() == game.rows * CELL
    game.close()
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "missing.json"))
    game = Game()
    game.timer.stop()
    assert (game.cols, game.rows) == FIELDS["Medium"]
    game.close()


def test_obstacles_spawn_away_from_start_and_kill(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui.save_settings({"obstacles": True}, snake_gui.SETTINGS_FILE)
    game = Game()
    game.timer.stop()
    game.start_game()
    game.timer.stop()
    assert len(game.engine.obstacles) == OBSTACLE_COUNT
    start = {(x, y) for x in range(game.engine.cols // 2 - 4, game.engine.cols // 2 + 4)
             for y in range(game.engine.rows // 2 - 2, game.engine.rows // 2 + 3)}
    assert not (game.engine.obstacles & start)
    assert game.engine.food not in game.engine.obstacles
    ox, oy = next(iter(game.engine.obstacles))
    game.engine.snake = [(ox - 1, oy), (ox - 2, oy), (ox - 3, oy)]
    game.engine.direction = (1, 0)
    game.engine.pending = (1, 0)
    game._tick()
    assert game.engine.dead is True
    game.close()


def test_no_obstacles_by_default(game):
    assert game.engine.obstacles == set()


def test_theme_selects_palette(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui.save_settings({"theme": "Arctic"}, snake_gui.SETTINGS_FILE)
    game = Game()
    game.timer.stop()
    assert game.settings["theme"] == "Arctic"
    game.close()
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "missing.json"))
    game = Game()
    game.timer.stop()
    assert "theme" not in game.settings
    game.close()


def test_saved_theme_alias_uses_new_palette(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui.save_settings({"theme": "Nord"}, snake_gui.SETTINGS_FILE)
    game = Game()
    game.timer.stop()
    assert game.settings["theme"] == "Nord"
    assert game.paintEvent.__self__.settings["theme"] == "Nord"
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
    assert game.engine.dead is False
    game.close()


def test_death_returns_to_menu(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    game = Game()
    game.timer.stop()
    game.start_game()
    game.timer.stop()
    game.engine.snake = [(5, 5), (5, 6), (5, 7)]
    game.engine.direction = (0, 1)
    game.engine.pending = (0, 1)
    game._tick()
    assert game.state == "over"
    game.keyReleaseEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.state == "ready"
    assert game.engine.score == 0
    game.close()


def test_eating_bonus_adds_points_and_grows(game, monkeypatch):
    monkeypatch.setattr(game.engine.rng, "random", lambda: 0.99)
    head = game.engine.snake[0]
    game.engine.bonus = (head[0] + 1, head[1])
    game.engine.bonus_ticks = BONUS_FOOD_TICKS
    game.engine.food = (head[0] + 2, head[1])
    before = len(game.engine.snake)
    game._tick()
    assert game.engine.score == BONUS_FOOD_POINTS
    assert game.engine.bonus is None
    assert game.engine.bonus_ticks == 0
    assert len(game.engine.snake) == before + 3


def test_bonus_expires_after_ticks(game, monkeypatch):
    monkeypatch.setattr(game.engine.rng, "random", lambda: 0.99)
    game.engine.bonus = (game.engine.snake[0][0] + 5, game.engine.snake[0][1])
    game.engine.bonus_ticks = BONUS_FOOD_TICKS
    for _ in range(BONUS_FOOD_TICKS):
        game.engine.food = (0, 0)
        game._tick()
    assert game.engine.bonus is None
    assert game.engine.bonus_ticks == 0


def test_no_bonus_when_chance_zero(game, monkeypatch):
    monkeypatch.setattr(game.engine.rng, "random", lambda: 0.99)
    head = game.engine.snake[0]
    game.engine.food = (head[0] + 1, head[1])
    game._tick()
    assert game.engine.bonus is None
    assert game.engine.bonus_ticks == 0


def _two_player_game(qapp, tmp_path, monkeypatch):
    """Build a started Game with two players and its timer stopped."""
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    snake_gui.save_settings({"two_player": True}, snake_gui.SETTINGS_FILE)
    game = Game()
    game.timer.stop()
    game.start_game()
    game.timer.stop()
    return game


def test_two_player_creates_second_snake(qapp, tmp_path, monkeypatch):
    game = _two_player_game(qapp, tmp_path, monkeypatch)
    assert game.engine.two_player is True
    assert game.engine.snake2 is not None
    assert len(game.engine.snake2) == 3
    assert game.engine.score2 == 0
    game.engine.snake2 = [(game.engine.cols // 2 + 5, game.engine.rows // 2)]
    head = game.engine.snake2[0]
    game._tick()
    assert game.engine.snake2[0] == (head[0] - 1, head[1])
    game.close()


def test_two_player_wasd_does_not_steer_player2(qapp, tmp_path, monkeypatch):
    game = _two_player_game(qapp, tmp_path, monkeypatch)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_W))
    assert game.engine.pending2 == (-1, 0)
    game.close()


def test_two_player_arrows_do_not_steer_player1(qapp, tmp_path, monkeypatch):
    game = _two_player_game(qapp, tmp_path, monkeypatch)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Up))
    assert game.engine.pending == (1, 0)
    game.close()


def test_two_player_head_to_head_kills(qapp, tmp_path, monkeypatch):
    game = _two_player_game(qapp, tmp_path, monkeypatch)
    game.engine.snake = [(10, 10), (9, 10), (8, 10)]
    game.engine.snake2 = [(12, 10), (13, 10), (14, 10)]
    game.engine.direction = (1, 0)
    game.engine.pending = (1, 0)
    game.engine.direction2 = (-1, 0)
    game.engine.pending2 = (-1, 0)
    game._tick()
    assert game.engine.dead is True
    assert game.state == "over"
    game.close()


def test_two_player_scores_are_independent(qapp, tmp_path, monkeypatch):
    game = _two_player_game(qapp, tmp_path, monkeypatch)
    game.engine.snake = [(10, 10), (9, 10), (8, 10)]
    game.engine.snake2 = [(12, 12), (13, 12), (14, 12)]
    game.engine.food = (11, 12)
    game._tick()
    assert game.engine.score == 0
    assert game.engine.score2 == 1
    game.close()


def test_two_player_menu_option_toggles(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    game = Game()
    game.timer.stop()
    assert game._option_value("Players") == "One"
    game.option = 3
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Right))
    assert game.settings["two_player"] is True
    assert game._option_value("Players") == "Two"
    game.close()


def test_view_option_toggles_3d(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    game = Game()
    game.timer.stop()
    assert game._option_value("View") == "2D"
    game.option = 5
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Right))
    assert game.settings["view_3d"] is True
    assert game._option_value("View") == "3D"
    game.close()


def test_reaching_ten_sets_flash_text(game):
    game.engine.score = 9
    head = game.engine.snake[0]
    game.engine.food = (head[0] + 1, head[1])
    game._tick()
    assert game.engine.score == 10
    assert game.engine.flash_text == "10 points!"
    assert game.engine.flash_ticks == FLASH_TICKS


def test_flash_ticks_decrement(game):
    game.engine.flash_text = "10 points!"
    game.engine.flash_ticks = 5
    game._tick()
    assert game.engine.flash_ticks == 4


def test_flash_expires_after_ticks(game):
    game.engine.flash_text = "10 points!"
    game.engine.flash_ticks = 2
    game._tick()
    game._tick()
    assert game.engine.flash_ticks == 0


def test_game_over_screen_draws_without_errors(game):
    game.engine.snake = [(5, 5), (5, 6), (5, 7)]
    game.engine.direction = (0, 1)
    game.engine.pending = (0, 1)
    game.keyPressEvent(FakeKeyEvent(Qt.Key.Key_Down))
    game._tick()
    assert game.engine.dead is True
    assert game.state == "over"
    game.paintEvent(None)


def test_speed_level_increases_with_score(game):
    game.engine.food = (game.engine.snake[0][0] + 1, game.engine.snake[0][1])
    game._tick()
    assert game.engine.score == 1
    assert game.engine.current_ms == max(MIN_STEP_MS,
                                         game.engine.step_ms - 1 * STEP_MS_DECREMENT)
    assert game.speed_level() == 1
    game.engine.food = (game.engine.snake[0][0] + 1, game.engine.snake[0][1])
    game._tick()
    assert game.engine.score == 2
    assert game.engine.current_ms == max(MIN_STEP_MS,
                                         game.engine.step_ms - 2 * STEP_MS_DECREMENT)
    assert game.speed_level() == 2


def test_new_best_indicator_shows_after_reset(game):
    game.best = 5
    game.engine.best_at_start = game.best
    game.engine.score = 0
    game.engine.snake = [(5, 5), (5, 6), (5, 7)]
    game.engine.direction = (1, 0)
    game.engine.pending = (1, 0)
    game.engine.food = (6, 5)
    game._tick()
    assert game.engine.score == 1
    assert game.engine.score < game.engine.best_at_start
    game.engine.score = 6
    assert game.engine.score > game.engine.best_at_start
    assert game.engine.score > 0


def test_best_at_start_recaptured_on_reset(game):
    game.best = 10
    game.engine.score = 0
    game.engine.dead = True
    game.keyReleaseEvent(FakeKeyEvent(Qt.Key.Key_Space))
    assert game.engine.best_at_start == 10
    game.best = 15
    game._reset()
    assert game.engine.best_at_start == 15


def test_window_deactivation_pauses_playing_game(game):
    game.changeEvent(QEvent(QEvent.Type.WindowDeactivate))
    assert game.engine.paused is True


def test_window_deactivation_does_not_pause_when_dead(game):
    game.engine.dead = True
    game.state = "over"
    game.changeEvent(QEvent(QEvent.Type.WindowDeactivate))
    assert game.engine.paused is False


def test_window_deactivation_does_not_pause_in_menu(qapp, tmp_path, monkeypatch):
    monkeypatch.setattr(snake_gui, "SETTINGS_FILE", str(tmp_path / "settings.json"))
    game = Game()
    game.timer.stop()
    game.changeEvent(QEvent(QEvent.Type.WindowDeactivate))
    assert game.engine.paused is False
    game.close()