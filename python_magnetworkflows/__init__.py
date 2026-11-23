"""Workflows for Python Magnet Workflows."""

__author__ = "Christophe Trophime"
__email__ = "christophe.trophime@lncmi.cnrs.fr"

# Version is read from package metadata (defined in pyproject.toml)
# This ensures a single source of truth for the version number
from importlib.metadata import PackageNotFoundError, version

try:
    __version__ = version("python-magnetworkflows")
except PackageNotFoundError:
    # Package not installed (e.g., running from source without install)
    # This is expected during development before running `pip install -e .`
    __version__ = "0.0.0+unknown"
