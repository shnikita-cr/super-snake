"""Pygame port of the desktop snake game for the pygbag web build.

This module exists only for the browser edition packaged by pygbag. It
mirrors the desktop rules from snake_gui.py: infinite wrapping field,
difficulty and field options from the start menu, obstacles, themes,
bonus food, and a top-10 local leaderboard stored in localStorage.
"""
import asyncio
import json
import random
import sys

import pygame

CELL = 20
COLS, ROWS = 30, 20
STEP_MS = 100
MIN_STEP_MS = 40
STEP_MS_DECREMENT = 5
BONUS_CHANCE = 0.25
BONUS_TICKS = 40
BONUS_POINTS = 5
OBSTACLE_COUNT = 10
LEADERBOARD_KEY = "snake_leaderboard"

DIFFICULTIES = {"Chill": 150, "Normal": 100, "Fast": 70}
FIELDS = {"Small": (20, 14), "Medium": (30, 20), "Large": (40, 26)}
THEMES = {
    "Mocha": {"bg": "#1e1e2e", "food": "#f38ba8", "head": "#89b4fa",
              "body": "#94e2d5", "obstacle": "#585b70", "text": "#cdd6f4",
              "bonus": "#fab387"},
    "Latte": {"bg": "#eff1f5", "food": "#d20f39", "head": "#1e66f5",
              "body": "#40a02b", "obstacle": "#8c8fa1", "text": "#4c4f69",
              "bonus": "#fe640b"},
    "Nord": {"bg": "#2e3440", "food": "#bf616a", "head": "#88c0d0",
             "body": "#a3be8c", "obstacle": "#4c566a", "text": "#eceff4",
             "bonus": "#d08770"},
}
OPTIONS = [
    ("Difficulty", list(DIFFICULTIES)),
    ("Field", list(FIELDS)),
    ("Obstacles", ["Off", "On"]),
    ("Theme", list(THEMES)),
]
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
    """Start menu state: pick difficulty, field, obstacles and theme."""

    def __init__(self, game):
        self.game = game
        self.option = 0

    def value(self, name):
        if name == "Obstacles":
            return "On" if self.game.settings["obstacles"] else "Off"
        return self.game.settings[name.lower()]

    def set_value(self, name, value):
        if name == "Obstacles":
            self.game.settings["obstacles"] = value == "On"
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
    """Owns the game state and renders one frame per tick."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((COLS * CELL, ROWS * CELL))
        pygame.display.set_caption("Super Snake")
        self.settings = {"difficulty": "Normal", "field": "Medium",
                        "obstacles": False, "theme": "Mocha"}
        self.menu = Menu(self)
        self.state = "menu"
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 24)
        self.best = 0
        entries = _load_leaderboard()
        if entries:
            self.best = max(e["score"] for e in entries)

    def start_round(self):
        """Reset the field with the chosen options and start playing."""
        self.cols, self.rows = FIELDS.get(self.settings["field"], (COLS, ROWS))
        self.screen = pygame.display.set_mode((self.cols * CELL, self.rows * CELL))
        self.snake = [(self.cols // 2 - i, self.rows // 2) for i in range(3)]
        self.direction = (1, 0)
        self.pending = self.direction
        self.score = 0
        self.paused = False
        self.dead = False
        self.step_ms = DIFFICULTIES.get(self.settings["difficulty"], STEP_MS)
        self.obstacles = self._spawn_obstacles()
        self.food = self._spawn_food()
        self.bonus = None
        self.bonus_ticks = 0
        self.state = "playing"

    def _spawn_obstacles(self):
        """Scatter static blocks away from the snake's starting area."""
        if not self.settings["obstacles"]:
            return set()
        safe = {(x, y)
                for x in range(self.cols // 2 - 4, self.cols // 2 + 4)
                for y in range(self.rows // 2 - 2, self.rows // 2 + 3)}
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in safe]
        return set(random.sample(free, min(OBSTACLE_COUNT, len(free))))

    def _spawn_food(self):
        """Pick a free cell for the next food."""
        taken = set(self.snake) | self.obstacles
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in taken]
        return random.choice(free)

    def _spawn_bonus(self):
        """Place a bonus on a free cell; returns None when none is left."""
        taken = set(self.snake) | self.obstacles | {self.food, self.bonus}
        taken.discard(None)
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in taken]
        return random.choice(free) if free else None

    def _record(self):
        """Append the score to the leaderboard and keep the top ten."""
        if self.score <= 0:
            return
        entries = _load_leaderboard()
        entries.append({"score": self.score, "date": str(pygame.time.get_ticks())})
        entries.sort(key=lambda e: e["score"], reverse=True)
        entries = entries[:10]
        _save_leaderboard(entries)
        self.best = max(e["score"] for e in entries)

    def _tick(self):
        """Advance the snake one step."""
        head = ((self.snake[0][0] + self.pending[0]) % self.cols,
                (self.snake[0][1] + self.pending[1]) % self.rows)
        self.direction = self.pending
        self.snake.insert(0, head)
        ate = False
        if head == self.food:
            ate = True
            self.score += 1
            self.food = self._spawn_food()
            if random.random() < BONUS_CHANCE:
                self.bonus = self._spawn_bonus()
                self.bonus_ticks = BONUS_TICKS
        elif self.bonus is not None and head == self.bonus:
            self.score += BONUS_POINTS
            self.bonus = None
            self.bonus_ticks = 0
            self.snake.append(self.snake[-1])
            self.snake.append(self.snake[-1])
            ate = True
        if ate:
            self._restart_timer()
        else:
            self.snake.pop()
        if self.bonus is not None:
            self.bonus_ticks -= 1
            if self.bonus_ticks == 0:
                self.bonus = None
        if head in self.snake[1:] or head in self.obstacles:
            self.dead = True
            self._record()

    def _restart_timer(self):
        """Apply the score-based speed to the game clock."""
        self.current_ms = max(MIN_STEP_MS,
                              self.step_ms - self.score * STEP_MS_DECREMENT)

    def _draw(self):
        """Render the current state onto the screen."""
        theme = THEMES.get(self.settings["theme"], THEMES["Mocha"])
        self.screen.fill(pygame.Color(theme["bg"]))
        for x, y in self.obstacles:
            pygame.draw.rect(self.screen, pygame.Color(theme["obstacle"]),
                             (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2))
        fx, fy = self.food
        pygame.draw.rect(self.screen, pygame.Color(theme["food"]),
                         (fx * CELL + 1, fy * CELL + 1, CELL - 2, CELL - 2))
        if self.bonus is not None and (self.bonus_ticks // 5) % 2 == 0:
            bx, by = self.bonus
            pygame.draw.rect(self.screen, pygame.Color(theme["bonus"]),
                            (bx * CELL + 1, by * CELL + 1, CELL - 2, CELL - 2))
        for i, (x, y) in enumerate(self.snake):
            color = pygame.Color(theme["head"] if i == 0 else theme["body"])
            pygame.draw.rect(self.screen, color,
                             (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2))
        hud = self.font.render(f"Score: {self.score}   Best: {max(self.best, self.score)}",
                              True, pygame.Color(theme["text"]))
        self.screen.blit(hud, (8, 8))
        if self.dead:
            self._center(f"Game over. Score: {self.score}. Enter: menu", theme)
        elif self.paused:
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
                        if not self.dead:
                            self.paused = not self.paused
                    elif (direction := KEY_DIRS.get(event.key)) and (
                            direction[0] != -self.direction[0]
                            or direction[1] != -self.direction[1]):
                        self.pending = direction
            if self.state == "playing" and not self.paused and not self.dead:
                self._tick()
            if self.dead:
                self.state = "over"
            if self.state == "menu":
                self.menu.draw(self.screen, THEMES[self.settings["theme"]])
            else:
                self._draw()
            pygame.display.flip()
            self.clock.tick(60)
            await asyncio.sleep(0)


async def main():
    """Create the game and run it."""
    game = Game()
    await game.run()


if __name__ == "__main__":
    asyncio.run(main())
