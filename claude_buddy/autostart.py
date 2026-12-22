"""'Start with Windows' through the per-user Run registry key."""
import subprocess

from . import launch

_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
_NAME = "ClaudeBuddy"


def is_enabled():
    import winreg
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, _KEY) as key:
            winreg.QueryValueEx(key, _NAME)
        return True
    except OSError:
        return False


def set_enabled(enabled):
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
