"""Removes Claude Buddy from this computer."""
import os
import shutil
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from claude_buddy import (autostart, events, hooks, paths,  # noqa: E402
                          settings, shortcuts)


def main():
    if events.send("quit"):
        time.sleep(1.5)
    for step in (lambda: autostart.set_enabled(False), shortcuts.remove,
                 lambda: hooks.SETTINGS.exists() and hooks.update(False)):
        try:
            step()
        except (OSError, ValueError) as error:
            print("Atlandı:", error)
    os.chdir(Path.home())
    shutil.rmtree(paths.install_dir(), ignore_errors=True)
    shutil.rmtree(settings.data_dir(), ignore_errors=True)
    print("Claude Buddy kaldırıldı. Tarayıcı eklentisini "
          "chrome://extensions sayfasından silebilirsiniz.")


if __name__ == "__main__":
    main()
