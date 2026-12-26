"""Project version derived from the VCS history (git tags).

The version is a clean semantic number (X.Y.Z) taken from the latest tag,
with no dev suffix or commit hash. The release workflow bumps the patch
number automatically on every push to main.
"""
import os

try:
    from setuptools_scm import get_version

    # The package lives under src/, so the repository root is two levels up.
    _root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    __version__ = get_version(
        root=_root,
        version_scheme="only-version",
        local_scheme="no-local-version",
        fallback_version="0.1.0",
    )
except (LookupError, ValueError, OSError):
    __version__ = "0.1.0"
