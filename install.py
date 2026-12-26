"""Copies Claude Buddy to a permanent folder, adds a shortcut and starts it."""
import ctypes
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
TARGET = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ClaudeBuddy"
ITEMS = ("claude_buddy", "browser-extension", "run.pyw", "kisayol.pyw",
         "uninstall.py", "KALDIR.bat",
          "KURULUM.html")


def copy_files(target=TARGET):
    target.mkdir(parents=True, exist_ok=True)
    skip = shutil.ignore_patterns("__pycache__")
    for name in ITEMS:
        src = SOURCE / name
        if src.is_dir():
            shutil.copytree(src, target / name, dirs_exist_ok=True,
                            ignore=skip)
        else:
            shutil.copy2(src, target / name)


def main():
    if SOURCE == TARGET.resolve():
        print("Zaten kurulu. İndirdiğiniz klasördeki KUR.bat'i kullanın.")
        return
    sys.path.insert(0, str(SOURCE))
    from claude_buddy import events

    if events.send("quit"):  # stop an older copy before replacing it
        time.sleep(1)
    print("Dosyalar kopyalanıyor...")
    copy_files()
    subprocess.run([sys.executable, str(TARGET / "kisayol.pyw")], check=True)

    sys.path[0] = str(TARGET)
    for name in [m for m in sys.modules if m.startswith("claude_buddy")]:
        del sys.modules[name]
    from claude_buddy import launch
    subprocess.Popen(launch.command() + ["--settings"], cwd=TARGET)
    os.startfile(TARGET / "KURULUM.html")
    ctypes.windll.user32.MessageBoxW(
        None,
        "Masaüstüne 'Claude Buddy' kısayolu oluşturuldu!\n\n"
        "Açılan sayfada sıradaki adımlar anlatılıyor.",
        "Claude Buddy kuruldu", 0x40 | 0x40000)


if __name__ == "__main__":
    main()
