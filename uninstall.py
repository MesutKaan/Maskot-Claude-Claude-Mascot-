"""Removes Claude Buddy from this computer."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

TARGET = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ClaudeBuddy"
sys.path.insert(0, str(Path(__file__).resolve().parent))

from claude_buddy import autostart, events, hooks, settings  # noqa: E402


def main():
    events.send("quit")
    for step in (lambda: autostart.set_enabled(False),
                 lambda: hooks.SETTINGS.exists() and hooks.update(False)):
        try:
            step()
        except (OSError, ValueError) as error:
            print("Atlandı:", error)
    subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Remove-Item -ErrorAction SilentlyContinue (Join-Path "
                    "([Environment]::GetFolderPath('Desktop')) "
                    "'Claude Buddy.lnk')"])
    os.chdir(Path.home())
    shutil.rmtree(TARGET, ignore_errors=True)
    shutil.rmtree(settings.data_dir(), ignore_errors=True)
    print("Claude Buddy kaldırıldı. Tarayıcı eklentisini "
          "chrome://extensions sayfasından silebilirsiniz.")


if __name__ == "__main__":
    main()
