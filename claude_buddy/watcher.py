"""Runs the desktop-app watcher for this operating system, hidden."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _command():
    if sys.platform == "win32":
        script = ROOT / "masaustu_izle.ps1"
        return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-File", str(script), "-ParentId", str(os.getpid())]
    python = sys.executable
    if sys.platform.startswith("linux"):
        # The accessibility bindings belong to the system Python, not the venv.
        python = shutil.which("python3", path="/usr/bin") or python
    return [python, "-m", "claude_buddy.appwatch"]


class Watcher:
    def __init__(self):
        self.process = None

    def sync(self, wanted):
        """Start or stop the watcher so that it matches the setting."""
        if wanted and self.process is None:
            try:
                self.process = subprocess.Popen(
                    _command(), cwd=ROOT, stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except OSError:
                pass
        elif not wanted and self.process is not None:
            self.process.terminate()
            self.process = None
