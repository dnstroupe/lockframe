"""Lockframe: measured continuity checks for AI-generated video."""

from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("lockframe")
except PackageNotFoundError:  # pragma: no cover - running from a source tree without install
    __version__ = "0.0.0"

__all__ = ["__version__"]
