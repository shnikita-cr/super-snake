#!/usr/bin/env python3
"""Terminal snake game: arrow keys or WASD to steer, q to quit."""
import curses
import json
import random

STEP_MS = 100
MIN_STEP_MS = 40
STEP_MS_DECREMENT = 5
HIGHSCORE_FILE = "highscore.json"

KEY_DIRS = {
    curses.KEY_UP: (-1, 0), ord('w'): (-1, 0),
    curses.KEY_DOWN: (1, 0), ord('s'): (1, 0),
    curses.KEY_LEFT: (0, -1), ord('a'): (0, -1),
    curses.KEY_RIGHT: (0, 1), ord('d'): (0, 1),
}


def run(stdscr):
    """Run the game loop until the snake dies or the player quits.

    The snake list starts at the head so index 0 always reads as the head.
    """
    curses.curs_set(0)
    stdscr.nodelay(True)
    h, w = stdscr.getmaxyx()
    if h < 10 or w < 20:
        raise SystemExit("Terminal too small")

    snake = [(h // 2, w // 2 - i) for i in range(3)]
    direction = (0, 1)
    food = _spawn_food(snake, h, w)
    score = 0
    best = _load_best()

    while True:
        key = stdscr.getch()
        if key in (ord('q'), ord('Q')):
            return _finish(score, best)
        new = KEY_DIRS.get(key)
        if new and (new[0] != -direction[0] or new[1] != -direction[1]):
            direction = new

        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
        if head in snake or not (0 < head[0] < h - 1 and 0 < head[1] < w - 1):
            return _finish(score, best)

        snake.insert(0, head)
        if head == food:
            score += 1
            food = _spawn_food(snake, h, w)
        else:
            snake.pop()

        stdscr.erase()
        stdscr.addch(*food, '*')
        for y, x in snake:
            stdscr.addch(y, x, '#')
        stdscr.addstr(0, 0, f"Score: {score}   Best: {max(best, score)}")
        stdscr.refresh()
        curses.napms(max(MIN_STEP_MS, STEP_MS - score * STEP_MS_DECREMENT))


def _finish(score, best):
    """Persist a beaten highscore and return the final score."""
    if score > best:
        try:
            with open(HIGHSCORE_FILE, "w") as f:
                json.dump({"best": score}, f)
        except OSError:
            pass
    return score


def _load_best():
    """Read the stored highscore, treating a missing or corrupt file as 0."""
    try:
        with open(HIGHSCORE_FILE) as f:
            return int(json.load(f)["best"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def _spawn_food(snake, h, w):
    while True:
        pos = (random.randint(1, h - 2), random.randint(1, w - 2))
        if pos not in snake:
            return pos


if __name__ == "__main__":
    try:
        result = curses.wrapper(run)
        print(f"Game over. Score: {result}   Best: {_load_best()}")
    except KeyboardInterrupt:
        pass
