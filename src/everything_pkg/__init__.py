"""One-File Everything — a single file containing everything.

This package wraps the single-file everything.py module.
"""

import os as _os
import sys as _sys

# Add the parent directory to path so we can import everything.py
_pkg_dir = _os.path.dirname(_os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
if _pkg_dir not in _sys.path:
    _sys.path.insert(0, _pkg_dir)

# Import everything from the single file
from everything import (
    DB,
    Model,
    Test,
    EverythingCLI,
    HTTPServer,
    RequestHandler,
    Formatter,
    Debugger,
    CI,
    PackageManager,
    DataPoint,
    main,
)

__version__ = "1.0.0"
__all__ = [
    "DB", "Model", "Test", "EverythingCLI", "HTTPServer", "RequestHandler",
    "Formatter", "Debugger", "CI", "PackageManager", "DataPoint", "main",
]
