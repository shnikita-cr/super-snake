# Snake

Snake games in two editions: a terminal version built on curses and a
graphical version built on PyQt6. Both versions share the same rules: steer
the snake, eat the food, grow longer, and avoid colliding with yourself.
Every eaten food raises the score and speeds up the game, and the best score
persists between runs in `highscore.json`.

## Versions

### Terminal (curses)

Run in any terminal that supports curses. Hitting a wall or your own body
ends the game.

```sh
uv run python snake.py
```

### GUI (PyQt6)

A fixed-size window with an infinite field: the snake reappears on the
opposite edge when it leaves one side.

```sh
uv run python snake_gui.py
```

## Features

- Two independent editions from one repository: terminal and GUI
- Score-based speed-up: each point eaten shortens the step interval down to
  a floor, so the game gets faster as the score grows
- Persistent highscore stored in `highscore.json` in the working directory,
  shown next to the score as `Score: 3   Best: 7`
- Missing or corrupt highscore file is treated as a score of 0
- Pause and restart in the GUI edition

## Requirements

- Python 3.12
- [uv](https://docs.astral.sh/uv/) for dependency and environment management

## Install

```sh
uv sync
```

## Run

```sh
uv run python snake.py
uv run python snake_gui.py
```

## Controls

| Key | Terminal | GUI |
| --- | --- | --- |
| Arrow keys, WASD | Steer | Steer |
| q, Q, Escape | Quit | Quit |
| Space | - | Pause, then restart after death |
| Enter | - | Restart after death |

## Versioning

The project version comes from the VCS history through setuptools-scm, so
every commit produces a distinct version and no manual bump is required.
`version.py` exposes the derived value as `__version__`.
