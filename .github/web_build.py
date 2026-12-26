"""Build the pygbag web bundle from src/snake.

pygbag only packages main.py plus assets, so the shared snake modules have to
be copied next to the entry point and the imports have to be rewritten from
package-relative to flat imports.
"""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src" / "snake"
WEB = ROOT / "web"

RELATIVE_IMPORT = re.compile(r"from \.(engine_\w+) import")

WEB_MODULES = ("engine_core.py", "engine_data.py")


def stage() -> None:
    """Copy the web edition and its modules into web/ with flat imports."""
    if WEB.exists():
        shutil.rmtree(WEB)
    WEB.mkdir(parents=True)
    entry = (SRC / "web.py").read_text(encoding="utf-8")
    entry = RELATIVE_IMPORT.sub(r"from \1 import", entry)
    (WEB / "main.py").write_text(entry, encoding="utf-8")
    for module in WEB_MODULES:
        shutil.copyfile(SRC / module, WEB / module)


def build() -> None:
    """Run pygbag on the staged web/ folder."""
    subprocess.check_call([
        sys.executable, "-m", "pygbag", "--build",
        "--PYBUILD", "3.12",
        "--cdn", "https://pygame-web.github.io/cdn/0.9.3/",
        "web/",
    ])


if __name__ == "__main__":
    stage()
    build()
