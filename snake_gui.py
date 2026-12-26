#!/usr/bin/env python3
"""Змейка на PyQt6: стрелки или WASD, q — выход, пробел — пауза.
Поле бесконечное: на краю змейка появляется с противоположной стороны."""
import random
import sys

from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QFont, QPainter
from PyQt6.QtWidgets import QApplication, QWidget

CELL = 20
COLS, ROWS = 30, 20
W, H = COLS * CELL, ROWS * CELL
STEP_MS = 100

KEY_DIRS = {
    Qt.Key.Key_Up: (0, -1), Qt.Key.Key_W: (0, -1),
    Qt.Key.Key_Down: (0, 1), Qt.Key.Key_S: (0, 1),
    Qt.Key.Key_Left: (-1, 0), Qt.Key.Key_A: (-1, 0),
    Qt.Key.Key_Right: (1, 0), Qt.Key.Key_D: (1, 0),
}


class Game(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Змейка")
        self.setFixedSize(W, H)
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(STEP_MS)
        self._reset()

    def _reset(self):
        self.snake = [(COLS // 2 - i, ROWS // 2) for i in range(3)]  # голова первой
        self.direction = (1, 0)
        self.pending = self.direction
        self.score = 0
        self.paused = False
        self.dead = False
        self.food = self._spawn_food()

    def _spawn_food(self):
        free = [(x, y) for x in range(COLS) for y in range(ROWS)
                if (x, y) not in self.snake]
        return random.choice(free)

    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key.Key_Q, Qt.Key.Key_Escape):
            self.close()
        elif key == Qt.Key.Key_Space:
            if not self.dead:
                self.paused = not self.paused
        elif direction := KEY_DIRS.get(key):
            if (direction[0] != -self.direction[0]
                    or direction[1] != -self.direction[1]):
                self.pending = direction

    def _tick(self):
        if self.paused or self.dead:
            self.update()
            return
        self.direction = self.pending
        hx, hy = self.snake[0]
        # бесконечное поле: края заворачивают змейку на противоположную сторону
        head = ((hx + self.direction[0]) % COLS, (hy + self.direction[1]) % ROWS)
        if head in self.snake:
            self.dead = True
            self.update()
            return
        self.snake.insert(0, head)
        if head == self.food:
            self.score += 1
            self.food = self._spawn_food()
        else:
            self.snake.pop()
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor("#1e1e2e"))
        fx, fy = self.food
        p.setBrush(QColor("#f38ba8"))
        p.drawRect(fx * CELL + 1, fy * CELL + 1, CELL - 2, CELL - 2)
        p.setBrush(QColor("#a6e3a1"))
        for i, (x, y) in enumerate(self.snake):
            p.setBrush(QColor("#89b4fa") if i == 0 else QColor("#94e2d5"))
            p.drawRect(x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2)
        p.setPen(QColor("#cdd6f4"))
        p.setFont(QFont("Menlo", 12))
        p.drawText(8, 18, f"Счёт: {self.score}")
        if self.dead:
            self._center_text(p, "Игра окончена — пробел: заново")
        elif self.paused:
            self._center_text(p, "Пауза")

    def _center_text(self, p, text):
        p.setFont(QFont("Menlo", 18, QFont.Weight.Bold))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, text)

    def keyReleaseEvent(self, event):
        # после смерти пробел и Enter начинают новую игру
        if self.dead and event.key() in (Qt.Key.Key_Space, Qt.Key.Key_Return):
            self._reset()
        else:
            super().keyReleaseEvent(event)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = Game()
    game.show()
    sys.exit(app.exec())
