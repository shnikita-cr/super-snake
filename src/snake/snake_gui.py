#!/usr/bin/env python3
"""PyQt6 snake game: arrows or WASD to steer, q to quit, space to pause.

The field is infinite: the snake reappears on the opposite edge when it
leaves one side.
"""
import struct
import sys
import tempfile
import wave

from PyQt6.QtCore import QEvent, QRectF, Qt, QTimer, QUrl
from PyQt6.QtGui import QColor, QFont, QPainter
from PyQt6.QtMultimedia import QSoundEffect
from PyQt6.QtWidgets import QApplication, QWidget

from .engine_core import Engine
from .engine_data import (
    CELL,
    COLS,
    FIELDS,
    HIGHSCORE_FILE,
    OPTIONS,
    ROWS,
    SETTINGS_FILE,
    STEP_MS,
    THEME_ALIASES,
    THEMES,
)
from .engine_store import load_best, load_settings, save_best, save_settings
from .version import __version__

KEY_DIRS = {
    Qt.Key.Key_Up: (0, -1), Qt.Key.Key_W: (0, -1),
    Qt.Key.Key_Down: (0, 1), Qt.Key.Key_S: (0, 1),
    Qt.Key.Key_Left: (-1, 0), Qt.Key.Key_A: (-1, 0),
    Qt.Key.Key_Right: (1, 0), Qt.Key.Key_D: (1, 0),
}

P1_KEY_DIRS = {
    Qt.Key.Key_W: (0, -1),
    Qt.Key.Key_A: (-1, 0),
    Qt.Key.Key_S: (0, 1),
    Qt.Key.Key_D: (1, 0),
}

P2_KEY_DIRS = {
    Qt.Key.Key_Up: (0, -1),
    Qt.Key.Key_Down: (0, 1),
    Qt.Key.Key_Left: (-1, 0),
    Qt.Key.Key_Right: (1, 0),
}


def _make_tone(freq_hz, duration_ms, volume=0.3):
    """Generate a WAV file and return its path."""
    sample_rate = 44100
    n_samples = int(sample_rate * duration_ms / 1000)
    max_amplitude = 32767
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
        path = f.name
    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        for i in range(n_samples):
            t = i / sample_rate
            sample = int(max_amplitude * volume *
                         (1 if (t * freq_hz) % 1 < 0.5 else -1))
            wf.writeframes(struct.pack("<h", sample))
    return path


class Game(QWidget):
    def __init__(self):
        super().__init__()
        self.settings = load_settings(SETTINGS_FILE)
        self.best = load_best(HIGHSCORE_FILE)
        self.setWindowTitle(f"Snake {__version__}")
        self.current_ms = STEP_MS
        self.state = "ready"
        self.option = 0
        self.cols, self.rows = FIELDS.get(self.settings.get("field"), (COLS, ROWS))
        self.setFixedSize(self.cols * CELL, self.rows * CELL)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(STEP_MS)
        self._init_sounds()
        self._reset()

    def _init_sounds(self):
        """Create sound effects for eat and death."""
        self._eat_path = _make_tone(880, 60)
        self._death_path = _make_tone(110, 300)
        self.eat_sound = QSoundEffect()
        self.death_sound = QSoundEffect()
        self.eat_sound.setSource(QUrl.fromLocalFile(self._eat_path))
        self.death_sound.setSource(QUrl.fromLocalFile(self._death_path))

    def _play_sound(self, name):
        """Play a named sound effect unless muted."""
        if self.settings.get("muted"):
            return
        sound = getattr(self, f"{name}_sound")
        sound.play()

    def _reset(self):
        """Reset the game state through the shared engine.

        The snake list starts at the head so index 0 always reads as the head.
        """
        self.engine = Engine(self.settings, self.best)
        self._restart_timer(self.engine.step_ms)

    def _restart_timer(self, interval_ms):
        """Restart the tick timer and record the new interval."""
        self.current_ms = interval_ms
        self.timer.start(interval_ms)

    def _apply_field(self):
        """Apply the selected field size to the board and the window."""
        self.cols, self.rows = FIELDS.get(self.settings.get("field"), (COLS, ROWS))
        self.setFixedSize(self.cols * CELL, self.rows * CELL)

    def _option_value(self, name):
        if name == "Obstacles":
            return "On" if self.settings.get("obstacles") else "Off"
        if name == "Players":
            return "Two" if self.settings.get("two_player") else "One"
        if name == "Field":
            return self.settings.get("field", "Medium")
        if name == "View":
            return "3D" if self.settings.get("view_3d") else "2D"
        values = dict(OPTIONS)[name]
        return self.settings.get(name.lower(), values[0])

    def _set_option(self, name, value):
        if name == "Obstacles":
            self.settings["obstacles"] = value == "On"
        elif name == "Players":
            self.settings["two_player"] = value == "Two"
        elif name == "View":
            self.settings["view_3d"] = value == "3D"
        else:
            self.settings[name.lower()] = value
        save_settings(self.settings, SETTINGS_FILE)
        if name == "Field":
            self._apply_field()
            self._reset()
        elif name == "Players":
            self._reset()

    def _menu_key(self, key):
        if key == Qt.Key.Key_Up:
            self.option = (self.option - 1) % len(OPTIONS)
        elif key == Qt.Key.Key_Down:
            self.option = (self.option + 1) % len(OPTIONS)
        elif key in (Qt.Key.Key_Left, Qt.Key.Key_Right):
            name, values = OPTIONS[self.option]
            current = self._option_value(name)
            delta = -1 if key == Qt.Key.Key_Left else 1
            nxt = values[(values.index(current) + delta) % len(values)]
            self._set_option(name, nxt)
        elif key in (Qt.Key.Key_Space, Qt.Key.Key_Return):
            self.start_game()

    def start_game(self):
        """Leave the menu and begin a fresh round."""
        self._reset()
        self.state = "playing"

    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key.Key_Q, Qt.Key.Key_Escape):
            self.close()
        elif key == Qt.Key.Key_M and self.state == "playing":
            self.settings["muted"] = not self.settings.get("muted", False)
            save_settings(self.settings, SETTINGS_FILE)
        elif self.state == "ready":
            self._menu_key(key)
        elif self.state == "over":
            if key in (Qt.Key.Key_Space, Qt.Key.Key_Return):
                self.state = "ready"
        elif key == Qt.Key.Key_Space:
            if not self.engine.dead:
                self.engine.paused = not self.engine.paused
        elif self.engine.two_player:
            if key in P1_KEY_DIRS:
                self.engine.steer(P1_KEY_DIRS[key])
            elif key in P2_KEY_DIRS:
                self.engine.steer2(P2_KEY_DIRS[key])
        elif (direction := KEY_DIRS.get(key)):
            self.engine.steer(direction)

    def _tick(self):
        """Advance the game one step.

        Modulo wrap keeps the head inside the field, so the board is infinite.
        """
        event = self.engine.tick()
        if event == "death":
            self.state = "over"
            self._play_sound("death")
            self._save_best()
        elif event == "eat":
            self._play_sound("eat")
        elif event == "milestone":
            pass
        self.update()

    def _save_best(self):
        """Persist a beaten highscore of the winning player."""
        score = max(self.engine.score, self.engine.score2) \
            if self.engine.two_player else self.engine.score
        if self.engine.two_player and self.engine.score == self.engine.score2:
            return
        if score > self.best:
            self.best = score
            save_best(self.best, HIGHSCORE_FILE)

    def speed_level(self):
        """Compute the speed level based on how many decrements have occurred."""
        return self.engine.speed_level()

    def paintEvent(self, _):
        theme_name = THEME_ALIASES.get(self.settings.get("theme"),
                                       self.settings.get("theme"))
        theme = THEMES.get(theme_name, THEMES["Dark"])
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(theme["bg"]))
        if self.state == "ready":
            self._paint_menu(p, theme)
            return
        if self.settings.get("view_3d"):
            self._paint_board_3d(p, theme)
        else:
            self._paint_board_2d(p, theme)
        p.setPen(QColor(theme["text"]))
        p.setFont(QFont("Menlo", 12))
        if self.engine.two_player:
            score_text = (f"P1: {self.engine.score}"
                          f"   P2: {self.engine.score2}"
                          f"   Best: {max(self.best, self.engine.score, self.engine.score2)}")
        else:
            score_text = (f"Score: {self.engine.score}"
                          f"   Best: {max(self.best, self.engine.score)}")
        score_text += f"   Lv {self.speed_level()}"
        if self.settings.get("muted"):
            score_text += "   Muted"
        p.drawText(8, 18, score_text)
        if self.engine.score > self.engine.best_at_start and self.engine.score > 0:
            p.setPen(QColor(theme["food"]))
            p.drawText(8 + p.fontMetrics().horizontalAdvance(score_text), 18,
                       "  NEW BEST!")
        if self.engine.flash_ticks > 0:
            p.setFont(QFont("Menlo", 14, QFont.Weight.Bold))
            p.drawText(0, 40, self.width(), 24,
                       Qt.AlignmentFlag.AlignCenter, self.engine.flash_text)
        if self.engine.dead:
            if self.engine.two_player:
                self._center_text(p, f"Game over. P1: {self.engine.score}"
                                     f"   P2: {self.engine.score2}. Space: restart",
                                 theme["text"])
            else:
                self._paint_game_over(p, theme)
        elif self.engine.paused:
            self._center_text(p, "Paused", theme["text"])

    def _paint_snake(self, p, snake, head_color, body_color):
        """Draw one snake, head in its own color and the rest in the body color."""
        for i, (x, y) in enumerate(snake):
            p.setBrush(QColor(head_color if i == 0 else body_color))
            p.drawRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2)

    def _paint_board_2d(self, p, theme):
        """Draw the flat board: obstacles, food, bonus and both snakes."""
        p.setBrush(QColor(theme["obstacle"]))
        for x, y in self.engine.obstacles:
            p.drawRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2)
        fx, fy = self.engine.food
        p.setBrush(QColor(theme["food"]))
        p.drawRect(fx * CELL + 1, fy * CELL + 1, CELL - 2, CELL - 2)
        if self.engine.bonus is not None and \
                (self.engine.bonus_ticks // 5) % 2 == 0:
            bx, by = self.engine.bonus
            p.setBrush(QColor(theme["bonus"]))
            p.drawRect(bx * CELL + 1, by * CELL + 1, CELL - 2, CELL - 2)
        self._paint_snake(p, self.engine.snake, theme["head"], theme["body"])
        if self.engine.two_player:
            self._paint_snake(p, self.engine.snake2,
                              theme["head2"], theme["body2"])

    def _paint_board_3d(self, p, theme):
        """Draw a tilted board with raised blocks for obstacles, food and snakes."""
        geom = self._board_3d_geom()
        for y in range(self.engine.rows):
            shade = 110 + (y % 2) * 10
            p.fillRect(QRectF(geom["left"], geom["top_y"] + y * geom["row_h"],
                               geom["board_w"], geom["row_h"]),
                       QColor(theme["bg"]).darker(shade))
        for x, y in self.engine.obstacles:
            self._paint_block(p, geom, x, y,
                              QColor(theme["obstacle"]).lighter(120))
        fx, fy = self.engine.food
        self._paint_block(p, geom, fx, fy, QColor(theme["food"]))
        if self.engine.bonus is not None and \
                (self.engine.bonus_ticks // 5) % 2 == 0:
            bx, by = self.engine.bonus
            self._paint_block(p, geom, bx, by, QColor(theme["bonus"]))
        self._paint_snake_3d(p, self.engine.snake, theme, "head", "body")
        if self.engine.two_player:
            self._paint_snake_3d(p, self.engine.snake2, theme,
                                 "head2", "body2")

    def _board_3d_geom(self):
        """Board geometry for the 3D view, shared by its draw helpers."""
        cell = self.width() / self.engine.cols
        row_h = self.height() / (self.engine.rows + 3)
        board_w = self.engine.cols * cell
        board_h = self.engine.rows * row_h
        return {"left": (self.width() - board_w) / 2,
                "top_y": (self.height() - board_h) / 2,
                "cell": cell, "row_h": row_h, "board_w": board_w}

    def _paint_block(self, p, geom, x, y, color):
        """Draw one raised cell: a bright top face and a darker front face."""
        left_x = geom["left"] + x * geom["cell"]
        top = geom["top_y"] + y * geom["row_h"]
        depth = geom["row_h"] * 0.5
        p.setBrush(color.lighter(135))
        p.setPen(Qt.PenStyle.NoPen)
        p.drawRect(QRectF(left_x, top - depth, geom["cell"], geom["row_h"]))
        p.setBrush(color.darker(120))
        p.drawRect(QRectF(left_x, top + geom["row_h"] - depth,
                          geom["cell"], depth))

    def _paint_snake_3d(self, p, snake, theme, head_key, body_key):
        """Draw one snake on the 3D board, head in its own color."""
        geom = self._board_3d_geom()
        for i, (x, y) in enumerate(snake):
            color = QColor(theme[head_key if i == 0 else body_key])
            self._paint_block(p, geom, x, y, color)

    def _paint_menu(self, p, theme):
        p.setPen(QColor(theme["text"]))
        p.setFont(QFont("Menlo", 22, QFont.Weight.Bold))
        p.drawText(0, 60, self.width(), 40,
                   Qt.AlignmentFlag.AlignCenter, "SNAKE")
        y = self.height() // 2 - 40
        for i, (name, _values) in enumerate(OPTIONS):
            font = QFont("Menlo", 13,
                         QFont.Weight.Bold if i == self.option else QFont.Weight.Normal)
            p.setFont(font)
            prefix = "> " if i == self.option else "  "
            p.drawText(0, y + i * 30, self.width(), 24,
                       Qt.AlignmentFlag.AlignCenter,
                       prefix + f"{name}: {self._option_value(name)}")
        p.setFont(QFont("Menlo", 11))
        p.drawText(0, self.height() - 50, self.width(), 20,
                   Qt.AlignmentFlag.AlignCenter,
                   "Up/Down: choose   Left/Right: change   Space: start")

    def _paint_game_over(self, p, theme):
        """Draw the multi-line game over overlay."""
        lines = [
            ("Game over", 24, QFont.Weight.Bold),
            (f"Score: {self.engine.score}", 16, QFont.Weight.Normal),
            (f"Best: {max(self.best, self.engine.score)}", 16, QFont.Weight.Normal),
            ("Space: menu", 12, QFont.Weight.Normal),
        ]
        y = self.height() // 2 - 60
        for text, size, weight in lines:
            p.setPen(QColor(theme["text"]))
            p.setFont(QFont("Menlo", size, weight))
            p.drawText(0, y, self.width(), size + 8,
                       Qt.AlignmentFlag.AlignCenter, text)
            y += size + 12

    def _center_text(self, p, text, color):
        p.setPen(QColor(color))
        p.setFont(QFont("Menlo", 18, QFont.Weight.Bold))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, text)

    def changeEvent(self, event):
        """Pause the game automatically when the window loses focus."""
        if (event.type() == QEvent.Type.WindowDeactivate
                and self.state == "playing" and not self.engine.dead):
            self.engine.paused = True
            self.update()
        super().changeEvent(event)

    def keyReleaseEvent(self, event):
        """Return to the menu when Space or Enter arrives after death."""
        if self.engine.dead and event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return):
            self.state = "ready"
            self._reset()
        else:
            super().keyReleaseEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = Game()
    game.show()
    sys.exit(app.exec())
