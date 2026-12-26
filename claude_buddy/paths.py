"""Where Claude Buddy is installed on each operating system."""
import os
import sys
from pathlib import Path


def install_dir():
    if sys.platform == "win32":
        return Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ClaudeBuddy"
    if sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "ClaudeBuddy"
    return Path.home() / ".local" / "share" / "claude-buddy"
