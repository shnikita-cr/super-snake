"""Pygame web edition of snake, packaged by pygbag.

The game rules come from the shared engine (engine_core.py, engine_data.py),
so the browser build stays in sync with the desktop edition. Storage uses
pygame's local storage; the leaderboard holds the top-10 scores of this
browser.
"""
import asyncio
import json
import struct

import pygame

from .engine_core import Engine
from .engine_data import (
    CELL,
    DEFAULT_THEME,
    OPTIONS,
    THEME_ALIASES,
    THEMES,
)

LEADERBOARD_KEY = "snake_leaderboard"

KEY_DIRS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}

P1_KEY_DIRS = {
    pygame.K_w: (0, -1), pygame.K_a: (-1, 0),
    pygame.K_s: (0, 1), pygame.K_d: (1, 0),
}

P2_KEY_DIRS = {
    pygame.K_UP: (0, -1), pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0),
}


def _tone(freq_hz, duration_ms, volume=0.3):
    """Create a playable square-wave tone without an external audio asset."""
    sample_rate = 44100
    samples = int(sample_rate * duration_ms / 1000)
    frames = bytearray()
    for i in range(samples):
        t = i / sample_rate
        sample = int(32767 * volume * (1 if (t * freq_hz) % 1 < 0.5 else -1))
        frames.extend(struct.pack("<h", sample))
    return pygame.mixer.Sound(buffer=bytes(frames))


def _load_leaderboard():
    """Read the local leaderboard, treating a missing entry as empty."""
    try:
        raw = pygame.browser.local_storage[LEADERBOARD_KEY]
    except (AttributeError, KeyError, TypeError):
        return []
    try:
        data = json.loads(raw)
    except (TypeError, ValueError):
        return []
    return data if isinstance(data, list) else []


def _save_leaderboard(entries):
    """Store the leaderboard list as JSON in local storage."""
    try:
        pygame.browser.local_storage[LEADERBOARD_KEY] = json.dumps(entries)
    except (AttributeError, TypeError):
        pass


def _close_browser():
    """Close the current browser tab, or stop the page loop if closing fails."""
    try:
        import __EMSCRIPTEN__ as platform
    except ImportError:
        try:
            import aio
        except ImportError:
            return
        aio.exit = True
        return
    try:
        platform.window.close()
    except (AttributeError, TypeError):
        try:
            import aio
        except ImportError:
            pass
        else:
            aio.exit = True


class Menu:
    """Start menu state: pick difficulty, field, obstacles, players and theme."""

    def __init__(self, game):
        self.game = game
        self.option = 0

    def value(self, name):
        if name == "Obstacles":
            return "On" if self.game.settings["obstacles"] else "Off"
        if name == "Players":
            return "Two" if self.game.settings.get("two_player") else "One"
        if name == "View":
            return "3D" if self.game.settings["view_3d"] else "2D"
        return self.game.settings[name.lower()]

    def set_value(self, name, value):
        if name == "Obstacles":
            self.game.settings["obstacles"] = value == "On"
        elif name == "Players":
            self.game.settings["two_player"] = value == "Two"
        elif name == "View":
            self.game.settings["view_3d"] = value == "3D"
        else:
            self.game.settings[name.lower()] = value

    def handle(self, event):
        if event.key in (pygame.K_UP, pygame.K_w):
            self.option = (self.option - 1) % len(OPTIONS)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.option = (self.option + 1) % len(OPTIONS)
        elif event.key in (pygame.K_LEFT, pygame.K_a):
            name, values = OPTIONS[self.option]
            nxt = values[(values.index(self.value(name)) - 1) % len(values)]
            self.set_value(name, nxt)
        elif event.key in (pygame.K_RIGHT, pygame.K_d):
            name, values = OPTIONS[self.option]
            nxt = values[(values.index(self.value(name)) + 1) % len(values)]
            self.set_value(name, nxt)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.game.start_round()

    def draw(self, surface, theme):
        font = pygame.font.Font(None, 28)
        big = pygame.font.Font(None, 52)
        hint = pygame.font.Font(None, 20)
        surface.fill(pygame.Color(theme["bg"]))
        title = big.render("SNAKE", True, pygame.Color(theme["text"]))
        surface.blit(title, title.get_rect(center=(surface.get_width() // 2, 60)))
        y = surface.get_height() // 2 - 40
        for i, (name, _values) in enumerate(OPTIONS):
            prefix = "> " if i == self.option else "  "
            text = font.render(prefix + f"{name}: {self.value(name)}", True,
                              pygame.Color(theme["text"]))
            surface.blit(text, text.get_rect(center=(surface.get_width() // 2, y + i * 34)))
        tip = hint.render("Up/Down: choose   Left/Right: change   Enter: start   M: mute",
                          True, pygame.Color(theme["text"]))
        surface.blit(tip, tip.get_rect(center=(surface.get_width() // 2,
                                               surface.get_height() - 40)))


class Game:
    """Owns the game state and renders browser frames at the configured rate."""

    def __init__(self):
        pygame.init()
        pygame.mixer.init()
        self.eat_sound = _tone(880, 60)
        self.death_sound = _tone(110, 300)
        self.screen = pygame.display.set_mode((30 * CELL, 20 * CELL))
        pygame.display.set_caption("Super Snake")
        self.settings = {"difficulty": "Normal", "field": "Medium",
                        "obstacles": False, "theme": DEFAULT_THEME,
                        "view_3d": False, "two_player": False, "muted": False}
        self.menu = Menu(self)
        self.state = "menu"
        self.clock = pygame.time.Clock()
        self.next_step_ms = 0
        self.font = pygame.font.Font(None, 24)
        self.best = 0
        entries = _load_leaderboard()
        if entries:
            self.best = max(e["score"] for e in entries)

    def start_round(self):
        """Reset the field with the chosen options and start playing."""
        self.engine = Engine(self.settings, self.best)
        self.next_step_ms = 0
        self.cols, self.rows = self.engine.cols, self.engine.rows
        self.screen = pygame.display.set_mode((self.cols * CELL, self.rows * CELL))
        self.state = "playing"

    def _play_sound(self, name):
        """Play a generated sound effect unless mute is enabled."""
        if not self.settings.get("muted"):
            getattr(self, f"{name}_sound").play()

    def _record(self):
        """Append the score to the leaderboard and keep the top ten."""
        if self.engine.score <= 0:
            return
        entries = _load_leaderboard()
        entries.append({"score": self.engine.score,
                        "date": str(pygame.time.get_ticks())})
        entries.sort(key=lambda e: e["score"], reverse=True)
        entries = entries[:10]
        _save_leaderboard(entries)
        self.best = max(e["score"] for e in entries)

    def _steer(self, key):
        """Send the key direction to the snake it belongs to.

        In two-player mode WASD steers the first snake and the arrows the
        second, matching the desktop edition.
        """
        if self.engine.two_player:
            if key in P1_KEY_DIRS:
                self.engine.steer(P1_KEY_DIRS[key])
            elif key in P2_KEY_DIRS:
                self.engine.steer2(P2_KEY_DIRS[key])
        elif (direction := KEY_DIRS.get(key)):
            self.engine.steer(direction)

    def _draw(self):
        """Render the current state onto the screen."""
        theme_name = THEME_ALIASES.get(self.settings["theme"], self.settings["theme"])
        theme = THEMES.get(theme_name, THEMES[DEFAULT_THEME])
        engine = self.engine
        self.screen.fill(pygame.Color(theme["bg"]))
        if self.settings["view_3d"]:
            self._draw_board_3d(theme)
        else:
            self._draw_board_2d(theme)
        if engine.two_player:
            hud = (f"P1: {engine.score}   P2: {engine.score2}"
                   f"   Best: {max(self.best, engine.score, engine.score2)}")
        else:
            hud = f"Score: {engine.score}   Best: {max(self.best, engine.score)}"
        if self.settings.get("muted"):
            hud += "   Muted"
        text = self.font.render(hud, True, pygame.Color(theme["text"]))
        self.screen.blit(text, (8, 8))
        if engine.dead:
            if engine.two_player:
                self._center(f"Game over. P1: {engine.score}"
                             f"   P2: {engine.score2}. Enter: menu", theme)
            else:
                self._center(f"Game over. Score: {engine.score}. Enter: menu",
                             theme)
        elif engine.paused:
            self._center("Paused", theme)

    def _draw_board_2d(self, theme):
        """Draw the flat board: obstacles, food, bonus and both snakes."""
        engine = self.engine
        for x, y in engine.obstacles:
            pygame.draw.rect(self.screen, pygame.Color(theme["obstacle"]),
                             (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2))
        fx, fy = engine.food
        pygame.draw.rect(self.screen, pygame.Color(theme["food"]),
                         (fx * CELL + 1, fy * CELL + 1, CELL - 2, CELL - 2))
        if engine.bonus is not None and (engine.bonus_ticks // 5) % 2 == 0:
            bx, by = engine.bonus
            pygame.draw.rect(self.screen, pygame.Color(theme["bonus"]),
                             (bx * CELL + 1, by * CELL + 1, CELL - 2, CELL - 2))
        self._draw_snake(engine.snake, theme["head"], theme["body"])
        if engine.two_player:
            self._draw_snake(engine.snake2, theme["head2"], theme["body2"])

    def _draw_snake(self, snake, head_color, body_color):
        """Draw one snake, head in its own color and the rest in the body color."""
        for i, (x, y) in enumerate(snake):
            color = pygame.Color(head_color if i == 0 else body_color)
            pygame.draw.rect(self.screen, color,
                             (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2))

    def _draw_board_3d(self, theme):
        """Draw a tilted board with raised blocks for obstacles, food and snakes."""
        engine = self.engine
        cell = self.screen.get_width() / engine.cols
        row_h = self.screen.get_height() / (engine.rows + 3)
        left = (self.screen.get_width() - engine.cols * cell) / 2
        top_y = (self.screen.get_height() - engine.rows * row_h) / 2
        for y in range(engine.rows):
            shade = 110 + (y % 2) * 10
            pygame.draw.rect(self.screen, pygame.Color(theme["bg"]).darker(shade),
                             (left, top_y + y * row_h, engine.cols * cell, row_h))
        for x, y in engine.obstacles:
            self._draw_block((left, top_y, cell, row_h), x, y,
                             pygame.Color(theme["obstacle"]).lighter(120))
        fx, fy = engine.food
        self._draw_block((left, top_y, cell, row_h), fx, fy,
                          pygame.Color(theme["food"]))
        if engine.bonus is not None and (engine.bonus_ticks // 5) % 2 == 0:
            bx, by = engine.bonus
            self._draw_block((left, top_y, cell, row_h), bx, by,
                            pygame.Color(theme["bonus"]))
        self._draw_snake_3d((left, top_y, cell, row_h), engine.snake, theme,
                            "head", "body")
        if engine.two_player:
            self._draw_snake_3d((left, top_y, cell, row_h), engine.snake2, theme,
                                "head2", "body2")

    def _draw_block(self, geom, x, y, color):
        """Draw one raised cell: a bright top face and a darker front face."""
        left, top_y, cell, row_h = geom
        left_x = left + x * cell
        top = top_y + y * row_h
        depth = row_h * 0.5
        pygame.draw.rect(self.screen, color.lighter(135),
                         (left_x, top - depth, cell, row_h))
        pygame.draw.rect(self.screen, color.darker(120),
                         (left_x, top + row_h - depth, cell, depth))

    def _draw_snake_3d(self, geom, snake, theme, head_key, body_key):
        """Draw one snake on the 3D board, head in its own color."""
        for i, (x, y) in enumerate(snake):
            color = pygame.Color(theme[head_key if i == 0 else body_key])
            self._draw_block(geom, x, y, color)

    def _center(self, text, theme):
        """Draw a centered message on the screen."""
        font = pygame.font.Font(None, 34)
        surf = font.render(text, True, pygame.Color(theme["text"]))
        self.screen.blit(surf, surf.get_rect(center=self.screen.get_rect().center))

    async def run(self):
        """Main loop: handle events, tick the game, draw, yield to the browser."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        _close_browser()
                        return
                    if self.state == "menu":
                        self.menu.handle(event)
                    elif self.state == "over":
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.state = "menu"
                    elif event.key == pygame.K_m:
                        self.settings["muted"] = not self.settings.get("muted", False)
                    elif event.key == pygame.K_SPACE:
                        if not self.engine.dead:
                            self.engine.paused = not self.engine.paused
                    elif self.state == "playing":
                        self._steer(event.key)
            if self.state == "playing":
                frame_ms = self.clock.tick(60)
                self.next_step_ms -= frame_ms
                while self.next_step_ms <= 0:
                    event_name = self.engine.tick()
                    self.next_step_ms += self.engine.current_ms
                    if event_name == "death":
                        self.state = "over"
                        self._play_sound("death")
                        self._record()
                        break
                    elif event_name == "eat":
                        self._play_sound("eat")
            if self.state == "menu":
                theme_name = THEME_ALIASES.get(self.settings["theme"], self.settings["theme"])
                self.menu.draw(self.screen, THEMES.get(theme_name, THEMES[DEFAULT_THEME]))
            else:
                self._draw()
            pygame.display.flip()
            await asyncio.sleep(0)


async def main():
    """Create the game and run it."""
    game = Game()
    await game.run()


if __name__ == "__main__":
    asyncio.run(main())