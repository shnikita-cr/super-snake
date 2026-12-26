#!/usr/bin/env python3
"""Terminal snake game: arrow keys or WASD to steer, q to quit."""
import curses
import random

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

    while True:
        key = stdscr.getch()
        if key in (ord('q'), ord('Q')):
            return score
        new = KEY_DIRS.get(key)
        if new and (new[0] != -direction[0] or new[1] != -direction[1]):
            direction = new

        head = (snake[0][0] + direction[0], snake[0][1] + direction[1])
        if head in snake or not (0 < head[0] < h - 1 and 0 < head[1] < w - 1):
            return score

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
        stdscr.addstr(0, 0, f"Score: {score}")
        stdscr.refresh()
        curses.napms(100)


def _spawn_food(snake, h, w):
    while True:
        pos = (random.randint(1, h - 2), random.randint(1, w - 2))
        if pos not in snake:
            return pos


if __name__ == "__main__":
    try:
        result = curses.wrapper(run)
        print(f"Game over. Score: {result}")
    except KeyboardInterrupt:
        pass
