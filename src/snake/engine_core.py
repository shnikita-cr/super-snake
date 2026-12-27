"""Game engine for snake: shared by the PyQt6 desktop and the pygbag web build.

The module holds every rule of the game (movement, wrapping field, food,
bonus, obstacles, scoring, speed-up, milestones) behind the single method
``Engine.tick``. It does not know about any graphics library: the caller
reads the state and draws it.
"""
import random

from .engine_data import (
    BONUS_FOOD_CHANCE,
    BONUS_FOOD_POINTS,
    BONUS_FOOD_TICKS,
    DIFFICULTIES,
    FIELDS,
    FLASH_TICKS,
    MIN_STEP_MS,
    OBSTACLE_COUNT,
    STEP_MS,
    STEP_MS_DECREMENT,
)


class Engine:
    """One round of the game: settings in, state out."""

    def __init__(self, settings, best=0):
        self.settings = settings
        self.best = best
        self.rng = random.Random()
        self.cols, self.rows = FIELDS.get(settings.get("field"), (30, 20))
        self.reset()

    def reset(self):
        """Reset the field with the current settings."""
        self.snake = [(self.cols // 2 - i, self.rows // 2) for i in range(3)]
        self.direction = (1, 0)
        self.pending = self.direction
        self.score = 0
        self.two_player = bool(self.settings.get("two_player"))
        if self.two_player:
            self.snake2 = [(self.cols // 2 + 1 + i, self.rows // 2)
                           for i in range(3)]
            self.direction2 = (-1, 0)
            self.pending2 = self.direction2
            self.score2 = 0
        self.paused = False
        self.dead = False
        self.flash_text = ""
        self.flash_ticks = 0
        self.best_at_start = self.best
        self.step_ms = DIFFICULTIES.get(self.settings.get("difficulty"), STEP_MS)
        self.current_ms = self.step_ms
        self.obstacles = self._spawn_obstacles()
        self.food = self._spawn_food()
        self.bonus = None
        self.bonus_ticks = 0

    def _spawn_obstacles(self):
        """Scatter static blocks away from the starting areas."""
        if not self.settings.get("obstacles"):
            return set()
        safe = {(x, y)
                for x in range(self.cols // 2 - 4, self.cols // 2 + 4)
                for y in range(self.rows // 2 - 2, self.rows // 2 + 3)}
        if self.two_player:
            safe |= {(x, y)
                     for x in range(self.cols // 2 + 1, self.cols // 2 + 5)
                     for y in range(self.rows // 2 - 2, self.rows // 2 + 3)}
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in safe]
        return set(self.rng.sample(free, min(OBSTACLE_COUNT, len(free))))

    def _spawn_food(self):
        """Pick a free cell for the next food."""
        taken = set(self.snake) | self.obstacles
        if self.two_player:
            taken |= set(self.snake2)
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in taken]
        return self.rng.choice(free)

    def _spawn_bonus(self):
        """Place a bonus on a free cell; returns None when none is left."""
        taken = set(self.snake) | self.obstacles | {self.food, self.bonus}
        taken.discard(None)
        free = [(x, y) for x in range(self.cols) for y in range(self.rows)
                if (x, y) not in taken]
        return self.rng.choice(free) if free else None

    def _speed(self):
        """Current step interval, lowered by the score."""
        return max(MIN_STEP_MS, self.step_ms - self.score * STEP_MS_DECREMENT)

    def speed_level(self):
        """Speed level based on how many decrements have occurred."""
        return (self.step_ms - self.current_ms) // STEP_MS_DECREMENT

    def steer(self, direction):
        """Set a pending direction when it is not a reversal."""
        if direction[0] != -self.direction[0] or direction[1] != -self.direction[1]:
            self.pending = direction

    def steer2(self, direction):
        """Set a pending direction for the second snake."""
        if direction[0] != -self.direction2[0] or direction[1] != -self.direction2[1]:
            self.pending2 = direction

    def tick(self):
        """Advance the game one step; returns the event name for the caller.

        The event is one of "death", "eat", "milestone", or None.
        """
        if self.flash_ticks > 0:
            self.flash_ticks -= 1
        if self.paused or self.dead:
            return None
        event = None
        self.direction = self.pending
        hx, hy = self.snake[0]
        head = ((hx + self.direction[0]) % self.cols,
                (hy + self.direction[1]) % self.rows)
        head2 = None
        if self.two_player:
            self.direction2 = self.pending2
            hx2, hy2 = self.snake2[0]
            head2 = ((hx2 + self.direction2[0]) % self.cols,
                     (hy2 + self.direction2[1]) % self.rows)
        if head in self.snake or head in self.obstacles:
            self.dead = True
            return "death"
        if self.two_player and (head2 in self.snake2 or head2 in self.obstacles
                                or head2 == head or head2 in self.snake
                                or head in self.snake2):
            self.dead = True
            return "death"
        self.snake.insert(0, head)
        if self.two_player:
            self.snake2.insert(0, head2)
        ate = False
        if head == self.food:
            ate = True
            self.score += 1
            event = "eat"
            if self.score % 10 == 0:
                self.flash_text = f"{self.score} points!"
                self.flash_ticks = FLASH_TICKS
                event = "milestone"
            self.food = self._spawn_food()
            if self.rng.random() < BONUS_FOOD_CHANCE:
                self.bonus = self._spawn_bonus()
                self.bonus_ticks = BONUS_FOOD_TICKS
        elif self.bonus is not None and head == self.bonus:
            self.score += BONUS_FOOD_POINTS
            self.bonus = None
            self.bonus_ticks = 0
            self.snake.append(self.snake[-1])
            self.snake.append(self.snake[-1])
            ate = True
        if ate:
            self.current_ms = self._speed()
        else:
            self.snake.pop()
        if self.two_player:
            if head2 == self.food:
                self.score2 += 1
                self.food = self._spawn_food()
            else:
                self.snake2.pop()
        if self.bonus is not None:
            self.bonus_ticks -= 1
            if self.bonus_ticks == 0:
                self.bonus = None
        return event