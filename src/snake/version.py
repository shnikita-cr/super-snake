"""Project version derived from the VCS history (jj or git).

setuptools-scm reads the repository state at import time, so every commit
produces a distinct version and no manual bump is ever required.
"""
import os

try:
    from setuptools_scm import get_version

    __version__ = get_version(
        root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
        fallback_version="0.1.0",
    )
except (LookupError, ValueError, OSError):
    __version__ = "0.1.0"
