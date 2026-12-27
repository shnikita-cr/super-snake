"""Generate the frozen application version module from project metadata."""

from pathlib import Path

from setuptools_scm import get_version


def main() -> None:
    """Write a plain version constant that does not import packaging tools."""
    version = get_version(
        version_scheme="only-version",
        local_scheme="no-local-version",
        fallback_version="0.1.0",
    )
    path = Path(__file__).resolve().parents[1] / "src" / "snake" / "version.py"
    path.write_text(
        '"""Project version used by the desktop and web interfaces."""\n\n'
        f"__version__ = {version!r}\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
