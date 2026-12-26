"""Start at login: registry (Windows), LaunchAgent (mac), autostart (Linux)."""
import plistlib
import subprocess
import sys
from pathlib import Path

from . import launch

_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_NAME = "ClaudeBuddy"


def _file():
    if sys.platform == "darwin":
        return Path.home() / "Library/LaunchAgents/com.claudebuddy.plist"
    return Path.home() / ".config/autostart/claude-buddy.desktop"


def desktop_entry(args, extra=""):
    quoted = " ".join('"%s"' % a.replace('"', '\\"') for a in args)
    return ("[Desktop Entry]\nType=Application\nName=Claude Buddy\n"
            "Exec=%s\nTerminal=false\n%s" % (quoted, extra))


def is_enabled():
    if sys.platform != "win32":
        return _file().exists()
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _KEY) as key:
            winreg.QueryValueEx(key, _NAME)
        return True
    except OSError:
        return False


def set_enabled(enabled):
    if sys.platform == "win32":
        import winreg
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, _KEY) as key:
            if enabled:
                winreg.SetValueEx(key, _NAME, 0, winreg.REG_SZ,
                                  subprocess.list2cmdline(launch.command()))
            else:
                try:
                    winreg.DeleteValue(key, _NAME)
                except FileNotFoundError:
                    pass
        return
    path = _file()
    if not enabled:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    if sys.platform == "darwin":
        path.write_bytes(plistlib.dumps({
            "Label": "com.claudebuddy", "RunAtLoad": True,
            "ProgramArguments": launch.command()}))
    else:
        path.write_text(desktop_entry(launch.command()), "utf-8")
