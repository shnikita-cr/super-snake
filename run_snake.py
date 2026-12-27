"""Entry point for the PyInstaller build.

Imports the desktop game as part of the ``snake`` package so relative
imports resolve inside the frozen application.
"""
import sys

from PyQt6.QtWidgets import QApplication

from snake.snake_gui import Game

if __name__ == "__main__":
    app = QApplication(sys.argv)
    game = Game()
    game.show()
    sys.exit(app.exec())