"""Checks for the generated game page canvas layout."""
import io
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".github"))

import pages_build

TEMPLATE = """<html><head>
    user_canvas_managed : 0,
    <style>
        canvas.emscripten { width: 100%; height: 100%; margin: 0 auto; }
    </style>
    <script src="{{cookiecutter.cdn}}/browserfs.min.js"></script>
</head></html>"""


def test_game_page_hands_canvas_layout_to_the_page(monkeypatch):
    """The runtime must not resize the canvas and the page must cap its size."""
    monkeypatch.setattr(
        pages_build.urllib.request, "urlopen",
        lambda url: io.BytesIO(TEMPLATE.encode("utf-8")),
    )
    page = pages_build.game_page()
    assert "user_canvas_managed : 1," in page
    assert "browserfs" not in page
    assert "canvas.emscripten { width: auto; height: auto; margin: auto;" in page
    assert "max-width: 100vw; max-height: 100vh;" in page
