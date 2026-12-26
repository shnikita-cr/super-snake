#!/bin/bash
# Run the snake game locally on macOS
# Requires: Python 3.12+, PyQt6 installed via uv

cd "$(dirname "$0")"

# Sync dependencies if needed
uv sync

# Run the game
uv run python -c "
import sys
sys.path.insert(0, 'src')
from snake.snake_gui import Game
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)
game = Game()
game.show()
app.exec()
"
