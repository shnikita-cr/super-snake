"""Tests for the curses game helpers in snake.py, without the game loop."""
import curses

import snake


def test_key_dirs_maps_keys_to_directions():
    assert snake.KEY_DIRS[curses.KEY_UP] == (-1, 0)
    assert snake.KEY_DIRS[ord("w")] == (-1, 0)
    assert snake.KEY_DIRS[curses.KEY_DOWN] == (1, 0)
    assert snake.KEY_DIRS[ord("s")] == (1, 0)
    assert snake.KEY_DIRS[curses.KEY_LEFT] == (0, -1)
    assert snake.KEY_DIRS[ord("a")] == (0, -1)
    assert snake.KEY_DIRS[curses.KEY_RIGHT] == (0, 1)
    assert snake.KEY_DIRS[ord("d")] == (0, 1)
    assert len(snake.KEY_DIRS) == 8


def test_spawn_food_never_lands_on_snake():
    occupied = [(y, x) for y in range(1, 9) for x in range(1, 9)][:50]
    for _ in range(200):
        pos = snake._spawn_food(occupied, 10, 10)
        assert pos not in occupied
        assert 1 <= pos[0] <= 8
        assert 1 <= pos[1] <= 8
