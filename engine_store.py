"""Persistent settings and highscore helpers shared by the editions.

Both editions read and write the same JSON files; only the file names
change between desktop (working directory) and web (local storage).
"""
import json


def load_settings(path):
    """Read a settings file, treating a missing or corrupt file as empty."""
    try:
        with open(path) as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_settings(settings, path):
    """Write the settings dict, ignoring filesystem errors."""
    try:
        with open(path, "w") as f:
            json.dump(settings, f)
    except OSError:
        pass


def load_best(path):
    """Read the stored highscore, treating a missing or corrupt file as 0."""
    try:
        with open(path) as f:
            return int(json.load(f)["best"])
    except (OSError, ValueError, KeyError, TypeError):
        return 0


def save_best(best, path):
    """Write the highscore, ignoring filesystem errors."""
    try:
        with open(path, "w") as f:
            json.dump({"best": best}, f)
    except OSError:
        pass