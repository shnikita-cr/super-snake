"""Data shared by the desktop (PyQt6) and web (pygame) editions.

Every tuning constant, palette and option list lives here so the two
editions stay in sync without copying values.
"""

CELL = 20
COLS, ROWS = 30, 20
FIELDS = {"Small": (20, 14), "Medium": (30, 20), "Large": (40, 26)}
STEP_MS = 100
MIN_STEP_MS = 40
STEP_MS_DECREMENT = 5
DIFFICULTIES = {"Chill": 150, "Normal": 100, "Fast": 70}
OBSTACLE_COUNT = 10
BONUS_FOOD_CHANCE = 0.25
BONUS_FOOD_TICKS = 40
BONUS_FOOD_POINTS = 5
FLASH_TICKS = 20
THEMES = {
    "Dark": {"bg": "#1e1e2e", "food": "#f38ba8", "head": "#89b4fa",
             "body": "#94e2d5", "obstacle": "#585b70", "text": "#cdd6f4",
             "bonus": "#fab387", "head2": "#fab387", "body2": "#f9e2af"},
    "Light": {"bg": "#eff1f5", "food": "#d20f39", "head": "#1e66f5",
              "body": "#40a02b", "obstacle": "#8c8fa1", "text": "#4c4f69",
              "bonus": "#fe640b", "head2": "#fe640b", "body2": "#df8e1d"},
    "Arctic": {"bg": "#2e3440", "food": "#bf616a", "head": "#88c0d0",
               "body": "#a3be8c", "obstacle": "#4c566a", "text": "#eceff4",
               "bonus": "#d08770", "head2": "#d08770", "body2": "#ebcb8b"},
}
THEME_ALIASES = {"Mocha": "Dark", "Latte": "Light", "Nord": "Arctic"}
DEFAULT_THEME = "Dark"
HIGHSCORE_FILE = "highscore.json"
SETTINGS_FILE = "settings.json"

OPTIONS = [
    ("Difficulty", list(DIFFICULTIES)),
    ("Field", ["Small", "Medium", "Large"]),
    ("Obstacles", ["Off", "On"]),
    ("Players", ["One", "Two"]),
    ("Theme", list(THEMES)),
    ("View", ["2D", "3D"]),
]