#!/usr/bin/env python3
"""PyQt6 snake game: arrows or WASD to steer, q to quit, space to pause.

The field is infinite: the snake reappears on the opposite edge when it
leaves one side.
"""
import json
import random
import struct
import sys
import tempfile
import wave

from PyQt6.QtCore import QEvent, Qt, QTimer, QUrl
from PyQt6.QtGui import QColor, QFont, QPainter
from PyQt6.QtMultimedia import QSoundEffect
from PyQt6.QtWidgets import QApplication, QWidget

from version import __version__

CELL = 20
COLS, ROWS = 30, 20
FIELDS = {"Small": (20, 14), "Medium": (30, 20), "Large": (40, 26)}
STEP_MS = 100
MIN_STEP_MS = 40
STEP_MS_DECREMENT = 5
DIFFICULTIES = {"Chill": 150, "Normal": 100, "Fast": 70}
OBSTACLE_COUNT = 10
BONUS_FOOD_CHANCE = 0.25
BONUS_FOOD_TICKS = 40
BONUS_FOOD_POINTS = 5
FLASH_TICKS = 20
THEMES = {
    "Mocha": {"bg": "#1e1e2e", "food": "#f38ba8", "head": "#89b4fa",
              "body": "#94e2d5", "obstacle": "#585b70", "text": "#cdd6f4",
              "bonus": "#fab387", "head2": "#fab387", "body2": "#f9e2af"},
    "Latte": {"bg": "#eff1f5", "food": "#d20f39", "head": "#1e66f5",
              "body": "#40a02b", "obstacle": "#8c8fa1", "text": "#4c4f69",
              "bonus": "#fe640b", "head2": "#fe640b", "body2": "#df8e1d"},
    "Nord": {"bg": "#2e3440", "food": "#bf616a", "head": "#88c0d0",
             "body": "#a3be8c", "obstacle": "#4c566a", "text": "#eceff4",
             "bonus": "#d08770", "head2": "#d08770", "body2": "#ebcb8b"},
}
HIGHSCORE_FILE = "highscore.json"
SETTINGS_FILE = "settings.json"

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

OPTIONS = [
    ("Difficulty", list(DIFFICULTIES)),
    ("Field", ["Small", "Medium", "Large"]),
    ("Obstacles", ["Off", "On"]),
    ("Players", ["One", "Two"]),
    ("Theme", list(THEMES)),
]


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
        self.settings = _load_settings()
        self.best = _load_best()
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
        """Reset the game state.

        The snake list starts at the head so index 0 always reads as the head.
        """
        self.snake = [(self.cols // 2 - i, self.rows // 2) for i in range(3)]
        self.direction = (1, 0)
        self.pending = self.direction
        self.score = 0
        self.two_player = bool(self.settings.get("two_player"))
        if self.two_player:
            self.snake2 = [(self.cols // 2 + 1 + i, self.rows // 2)
                           for i in range(3)]
            self.direction2 = (-1, 0)
            self.pending2 = self.direction2
            self.score2 = 0
        self.paused = False
        self.dead = False
        self.flash_text = ""
        self.flash_ticks = 0
        self.best_at_start = self.best
        self.step_ms = DIFFICULTIES.get(self.settings.get("difficulty"), STEP_MS)
        self.obstacles = self._spawn_obstacles()
        self.food = self._spawn_food()
        self.bonus = None
        self.bonus_ticks = 0
        self._restart_timer(self.step_ms)

    def _restart_timer(self, interval_ms):
        """Restart the tick timer and record the new interval."""
        self.current_ms = interval_ms
        self.timer.start(interval_ms)

    def _spawn_obstacles(self):
        """Scatter static blocks away from the starting areas."""
        if not self.settings.get("obstacles"):
            return set()
        safe = {(x, y)
                for x in range(self.cols // 2 - 4, self.cols // 2 + 4)
                for y in range(self.rows // 2 - 2, self.rows // 2 + 3)}
        if self.two_player:
            safe |= {(x, y)
                     for x in range(self.cols // 2 + 1, self.cols // 2 + 5)
                     for y in range(self.rows // 2 - 2, self.rows // 2 + 3)}
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in safe]
        return set(random.sample(free, min(OBSTACLE_COUNT, len(free))))

    def _spawn_food(self):
        taken = set(self.snake) | self.obstacles
        if self.two_player:
            taken |= set(self.snake2)
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in taken]
        return random.choice(free)

    def _spawn_bonus(self):
        """Place a bonus on a free cell; returns None when none is left."""
        taken = set(self.snake) | self.obstacles | {self.food, self.bonus}
        taken.discard(None)
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in taken]
        return random.choice(free) if free else None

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
        values = dict(OPTIONS)[name]
        return self.settings.get(name.lower(), values[0])

    def _set_option(self, name, value):
        if name == "Obstacles":
            self.settings["obstacles"] = value == "On"
        elif name == "Players":
            self.settings["two_player"] = value == "Two"
        else:
            self.settings[name.lower()] = value
        _save_settings(self.settings)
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
            _save_settings(self.settings)
        elif self.state == "ready":
            self._menu_key(key)
        elif self.state == "over":
            if key in (Qt.Key.Key_Space, Qt.Key.Key_Return):
                self.state = "ready"
        elif key == Qt.Key.Key_Space:
            if not self.dead:
                self.paused = not self.paused
        elif self.two_player:
            if key in P1_KEY_DIRS:
                self._steer(P1_KEY_DIRS[key], "pending", self.direction)
            elif key in P2_KEY_DIRS:
                self._steer(P2_KEY_DIRS[key], "pending2", self.direction2)
        elif (direction := KEY_DIRS.get(key)) and (
                direction[0] != -self.direction[0]
                or direction[1] != -self.direction[1]):
            self.pending = direction

    def _steer(self, direction, pending_attr, current):
        """Set a pending direction when it is not a reversal."""
        if direction[0] != -current[0] or direction[1] != -current[1]:
            setattr(self, pending_attr, direction)

    def _tick(self):
        """Advance the game one step.

        Modulo wrap keeps the head inside the field, so the board is infinite.
        """
        if self.flash_ticks > 0:
            self.flash_ticks -= 1
        if self.state != "playing" or self.paused or self.dead:
            self.update()
            return
        self.direction = self.pending
        hx, hy = self.snake[0]
        head = ((hx + self.direction[0]) % self.cols,
                (hy + self.direction[1]) % self.rows)
        head2 = None
        if self.two_player:
            self.direction2 = self.pending2
            hx2, hy2 = self.snake2[0]
            head2 = ((hx2 + self.direction2[0]) % self.cols,
                     (hy2 + self.direction2[1]) % self.rows)
        if head in self.snake or head in self.obstacles:
            self.dead = True
            self.state = "over"
            self._play_sound("death")
            self._save_best()
            self.update()
            return
        if self.two_player and (head2 in self.snake2 or head2 in self.obstacles
                                or head2 == head):
            self.dead = True
            self.state = "over"
            self._play_sound("death")
            self._save_best()
            self.update()
            return
        self.snake.insert(0, head)
        if self.two_player:
            self.snake2.insert(0, head2)
        ate = False
        if head == self.food:
            ate = True
            self.score += 1
            self._play_sound("eat")
            if self.score % 10 == 0:
                self.flash_text = f"{self.score} points!"
                self.flash_ticks = FLASH_TICKS
            self.food = self._spawn_food()
            if random.random() < BONUS_FOOD_CHANCE:
                self.bonus = self._spawn_bonus()
                self.bonus_ticks = BONUS_FOOD_TICKS
        elif self.bonus is not None and head == self.bonus:
            self.score += BONUS_FOOD_POINTS
            self.bonus = None
            self.bonus_ticks = 0
            self.snake.append(self.snake[-1])
            self.snake.append(self.snake[-1])
            ate = True
        if ate:
            self._restart_timer(max(MIN_STEP_MS,
                                   self.step_ms - self.score * STEP_MS_DECREMENT))
        else:
            self.snake.pop()
        if self.two_player:
            if head2 == self.food:
                self.score2 += 1
                self.food = self._spawn_food()
            else:
                self.snake2.pop()
        if self.bonus is not None:
            self.bonus_ticks -= 1
            if self.bonus_ticks == 0:
                self.bonus = None
        self.update()

    def _save_best(self):
        """Persist a beaten highscore of the winning player."""
        score = max(self.score, self.score2) if self.two_player else self.score
        if self.two_player and self.score == self.score2:
            return
        if score > self.best:
            self.best = score
            try:
                with open(HIGHSCORE_FILE, "w") as f:
                    json.dump({"best": self.best}, f)
            except OSError:
                pass

    def speed_level(self):
        """Compute the speed level based on how many decrements have occurred."""
        return (self.step_ms - self.current_ms) // STEP_MS_DECREMENT

    def paintEvent(self, _):
        theme = THEMES.get(self.settings.get("theme"), THEMES["Mocha"])
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(theme["bg"]))
        if self.state == "ready":
            self._paint_menu(p, theme)
            return
        p.setBrush(QColor(theme["obstacle"]))
        for x, y in self.obstacles:
            p.drawRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2)
        fx, fy = self.food
        p.setBrush(QColor(theme["food"]))
        p.drawRect(fx * CELL + 1, fy * CELL + 1, CELL - 2, CELL - 2)
        if self.bonus is not None and (self.bonus_ticks // 5) % 2 == 0:
            bx, by = self.bonus
            p.setBrush(QColor(theme["bonus"]))
            p.drawRect(bx * CELL + 1, by * CELL + 1, CELL - 2, CELL - 2)
        self._paint_snake(p, self.snake, theme["head"], theme["body"])
        if self.two_player:
            self._paint_snake(p, self.snake2, theme["head2"], theme["body2"])
        p.setPen(QColor(theme["text"]))
        p.setFont(QFont("Menlo", 12))
        if self.two_player:
            score_text = (f"P1: {self.score}   P2: {self.score2}"
                          f"   Best: {max(self.best, self.score, self.score2)}")
        else:
            score_text = f"Score: {self.score}   Best: {max(self.best, self.score)}"
        score_text += f"   Lv {self.speed_level()}"
        if self.settings.get("muted"):
            score_text += "   Muted"
        p.drawText(8, 18, score_text)
        if self.score > self.best_at_start and self.score > 0:
            p.setPen(QColor(theme["food"]))
            p.drawText(8 + p.fontMetrics().horizontalAdvance(score_text), 18,
                       "  NEW BEST!")
        if self.flash_ticks > 0:
            p.setFont(QFont("Menlo", 14, QFont.Weight.Bold))
            p.drawText(0, 40, self.width(), 24,
                       Qt.AlignmentFlag.AlignCenter, self.flash_text)
        if self.dead:
            if self.two_player:
                self._center_text(p, f"Game over. P1: {self.score}"
                                     f"   P2: {self.score2}. Space: restart",
                                 theme["text"])
            else:
                self._paint_game_over(p, theme)
        elif self.paused:
            self._center_text(p, "Paused", theme["text"])

    def _paint_snake(self, p, snake, head_color, body_color):
        """Draw one snake, head in its own color and the rest in the body color."""
        for i, (x, y) in enumerate(snake):
            p.setBrush(QColor(head_color if i == 0 else body_color))
            p.drawRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2)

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
            (f"Score: {self.score}", 16, QFont.Weight.Normal),
            (f"Best: {max(self.best, self.score)}", 16, QFont.Weight.Normal),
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
                and self.state == "playing" and not self.dead):
            self.paused = True
            self.update()
        super().changeEvent(event)

    def keyReleaseEvent(self, event):
        """Return to the menu when Space or Enter arrives after death."""
        if self.dead and event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return):
            self.state = "ready"
            self._reset()
        else:
            super().keyReleaseEvent(event)


def _load_settings():
    """Read settings.json, treating a missing or corrupt file as empty."""
    try:
        with open(SETTINGS_FILE) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def _save_settings(settings):
    """Write the settings dict, ignoring filesystem errors."""
    try:
        with open(SETTINGS_FILE, "w") as f:
            json.dump(settings, f)
    except OSError:
        pass


def _load_best():
    """Read the stored highscore, treating a missing or corrupt file as 0."""
    try:
        with open(HIGHSCORE_FILE) as f:
            return int(json.load(f)["best"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = Game()
    game.show()
    sys.exit(app.exec())
