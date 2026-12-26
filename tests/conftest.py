"""Shared pytest setup: force offscreen Qt before any PyQt6 import."""
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
