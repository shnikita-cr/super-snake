"""Pygame web edition of snake, packaged by pygbag.

The game rules come from the shared engine (engine_core.py, engine_data.py),
so the browser build stays in sync with the desktop edition. Storage uses
pygame's local storage; the leaderboard holds the top-10 scores of this
browser.
"""
import asyncio
import json
import sys

import pygame

from .engine_core import Engine
from .engine_data import (
    CELL,
    OPTIONS,
    THEMES,
)

LEADERBOARD_KEY = "snake_leaderboard"

KEY_DIRS = {
    pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
    pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
    pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
    pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
}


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
        tip = hint.render("Up/Down: choose   Left/Right: change   Enter: start",
                          True, pygame.Color(theme["text"]))
        surface.blit(tip, tip.get_rect(center=(surface.get_width() // 2,
                                               surface.get_height() - 40)))


class Game:
    """Owns the game state and renders browser frames at the configured rate."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((30 * CELL, 20 * CELL))
        pygame.display.set_caption("Super Snake")
        self.settings = {"difficulty": "Normal", "field": "Medium",
                        "obstacles": False, "theme": "Mocha",
                        "view_3d": False, "two_player": False}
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

    def _draw(self):
        """Render the current state onto the screen."""
        theme = THEMES.get(self.settings["theme"], THEMES["Mocha"])
        engine = self.engine
        self.screen.fill(pygame.Color(theme["bg"]))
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
        for i, (x, y) in enumerate(engine.snake):
            color = pygame.Color(theme["head"] if i == 0 else theme["body"])
            pygame.draw.rect(self.screen, color,
                             (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2))
        hud = self.font.render(f"Score: {engine.score}   Best: {max(self.best, engine.score)}",
                              True, pygame.Color(theme["text"]))
        self.screen.blit(hud, (8, 8))
        if engine.dead:
            self._center(f"Game over. Score: {engine.score}. Enter: menu", theme)
        elif engine.paused:
            self._center("Paused", theme)

    def _center(self, text, theme):
        """Draw a centered message on the screen."""
        font = pygame.font.Font(None, 34)
        surf = font.render(text, True, pygame.Color(theme["text"]))
        self.screen.blit(surf, surf.get_rect(center=self.screen.get_rect().center))

    async def run(self):
        """Main loop: handle events, tick the game, draw, yield to the browser."""
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_q:
                        pygame.quit()
                        sys.exit()
                    if self.state == "menu":
                        self.menu.handle(event)
                    elif self.state == "over":
                        if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.state = "menu"
                    elif event.key == pygame.K_SPACE:
                        if not self.engine.dead:
                            self.engine.paused = not self.engine.paused
                    elif (direction := KEY_DIRS.get(event.key)):
                        self.engine.steer(direction)
            if self.state == "playing":
                frame_ms = self.clock.tick(60)
                self.next_step_ms -= frame_ms
                while self.next_step_ms <= 0:
                    event_name = self.engine.tick()
                    self.next_step_ms += self.engine.current_ms
                    if event_name == "death":
                        self.state = "over"
                        self._record()
                        break
            if self.state == "menu":
                self.menu.draw(self.screen, THEMES[self.settings["theme"]])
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