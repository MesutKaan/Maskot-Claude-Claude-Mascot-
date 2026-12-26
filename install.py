"""Installs Claude Buddy for the current user (Windows, macOS, Linux)."""
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))

from claude_buddy import events, launch, paths  # noqa: E402

TARGET = paths.install_dir()
ITEMS = ("claude_buddy", "browser-extension", "run.pyw", "kisayol.pyw",
         "masaustu_izle.ps1", "uninstall.py", "KALDIR.bat", "kaldir.sh",
         "KURULUM.html")
PACKAGE = "PySide6-Essentials"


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
    guide = target / "KURULUM.html"
    guide.write_text(guide.read_text("utf-8").replace(
        "{{KLASOR}}", str(target)), "utf-8")


def make_venv():
    """A private environment, so nothing is added to the system Python."""
    folder = TARGET / "venv"
    python = folder / ("Scripts/python.exe" if sys.platform == "win32"
                       else "bin/python")
    works = python.exists() and subprocess.run(
        [str(python), "-m", "pip", "--version"],
        capture_output=True).returncode == 0
    if not works:
        subprocess.run([sys.executable, "-m", "venv", "--clear", str(folder)],
                       check=True)
    print("Ek paket indiriliyor (%s), birkaç dakika sürebilir..." % PACKAGE)
    subprocess.run([str(python), "-m", "pip", "install", "--upgrade",
                    "--disable-pip-version-check", PACKAGE], check=True)
    return python


# Runs inside the new environment so saved paths point at it.
SETUP = """
import sys
sys.path.insert(0, sys.argv[1])
from claude_buddy import autostart, hooks, shortcuts
shortcuts.create()
if autostart.is_enabled():
    autostart.set_enabled(True)
try:
    if hooks.SETTINGS.exists() and '--hook' in hooks.SETTINGS.read_text('utf-8'):
        hooks.update(True)
except (OSError, ValueError):
    pass
"""


def main():
    if SOURCE == TARGET.resolve():
        print("Zaten kurulu. İndirdiğiniz klasördeki kurulumu çalıştırın.")
        return
    if events.send("quit"):  # stop an older copy before replacing it
        time.sleep(1.5)
    print("Dosyalar kopyalanıyor...")
    copy_files()
    python = make_venv()
    subprocess.run([str(python), "-c", SETUP, str(TARGET)], check=True)
    program = python.with_name("pythonw.exe")
    if not program.exists():
        program = python
    subprocess.Popen([str(program), str(TARGET / "run.pyw"), "--installed"],
                     cwd=TARGET, start_new_session=True,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    webbrowser.open((TARGET / "KURULUM.html").as_uri())
    print("Kuruldu. Masaüstüne 'Claude Buddy' kısayolu oluşturuldu.")


if __name__ == "__main__":
    main()
