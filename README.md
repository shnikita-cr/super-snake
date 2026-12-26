# Snake

Snake with a graphical interface built on PyQt6: steer the snake, eat the
food, grow longer, and avoid colliding with yourself. Every eaten food
raises the score and speeds up the game, and the best score persists between
runs in `highscore.json`.

## Gameplay

A fixed-size window with an infinite field: the snake reappears on the
opposite edge when it leaves one side. Colliding with your own body ends
the game.

## Features

- Score-based speed-up: each point eaten shortens the step interval down to
  a floor, so the game gets faster as the score grows
- Persistent highscore stored in `highscore.json` in the working directory,
  shown next to the score as `Score: 3   Best: 7`
- Missing or corrupt highscore file is treated as a score of 0
- Pause and restart

## Requirements

- Python 3.12
- [uv](https://docs.astral.sh/uv/) for dependency and environment management

## Install

```sh
uv sync
```

## Run

```sh
uv run python snake_gui.py
```

## Controls

| Key | Action |
| --- | --- |
| Arrow keys, WASD | Steer |
| q, Q, Escape | Quit |
| Space | Pause, then restart after death |
| Enter | Restart after death |

## Versioning

The project version comes from the VCS history through setuptools-scm, so
every commit produces a distinct version and no manual bump is required.
`version.py` exposes the derived value as `__version__`.