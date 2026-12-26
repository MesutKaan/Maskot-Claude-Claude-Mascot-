"""Desktop shortcut with the mascot as its icon."""
import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path

from . import autostart, launch
from .sprites import Canvas, draw_mascot

ROOT = Path(__file__).resolve().parent.parent

_WINDOWS = """
$desktop = [Environment]::GetFolderPath('Desktop')
$link = (New-Object -ComObject WScript.Shell).CreateShortcut("$desktop\\Claude Buddy.lnk")
$link.TargetPath = $env:BUDDY_EXE
$link.Arguments = $env:BUDDY_ARGS
$link.WorkingDirectory = $env:BUDDY_DIR
$link.IconLocation = $env:BUDDY_ICON
$link.Save()
"""


def make_icons(folder, size=256, scale=5):
    """Write buddy.png and buddy.ico."""
    art = Canvas(44, 34)
    draw_mascot(art, 22, 33)
    left = (size - art.width * scale) // 2
    top = (size - art.height * scale) // 2
    pixels = bytearray(size * size * 4)
    for y in range(art.height * scale):
        for x in range(art.width * scale):
            src = ((y // scale) * art.width + x // scale) * 4
            dst = ((top + y) * size + left + x) * 4
            pixels[dst:dst + 4] = art.data[src:src + 4]

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))

    rows = b"".join(b"\0" + pixels[y * size * 4:(y + 1) * size * 4]
                    for y in range(size))
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">2I5B", size, size, 8, 6, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))
    (folder / "buddy.png").write_bytes(png)
    # An .ico file may hold a PNG directly; width/height 0 means 256.
    (folder / "buddy.ico").write_bytes(struct.pack(
        "<3H4B2H2I", 0, 1, 1, 0, 0, 0, 0, 1, 32, len(png), 22) + png)


def desktop_dir():
    if sys.platform.startswith("linux"):
        try:  # the folder name is translated on some systems
            path = subprocess.run(["xdg-user-dir", "DESKTOP"], text=True,
                                  capture_output=True).stdout.strip()
            if path:
                return Path(path)
        except OSError:
            pass
    return Path.home() / "Desktop"


def shortcut_path():
    name = {"darwin": "Claude Buddy.command"}.get(sys.platform,
                                                  "claude-buddy.desktop")
    return desktop_dir() / name


def create():
    make_icons(ROOT)
    command = launch.command() + ["--settings"]
    if sys.platform == "win32":
        # Paths travel in environment variables, so spaces need no escaping.
        env = dict(os.environ, BUDDY_EXE=command[0],
                   BUDDY_ARGS=subprocess.list2cmdline(command[1:]),
                   BUDDY_DIR=str(ROOT), BUDDY_ICON=str(ROOT / "buddy.ico"))
        subprocess.run(["powershell", "-NoProfile", "-Command", _WINDOWS],
                       env=env, check=True)
        return
    if sys.platform == "darwin":
        quoted = " ".join("'%s'" % a.replace("'", "'\\''") for a in command)
        text = "#!/bin/sh\nnohup %s >/dev/null 2>&1 &\n" % quoted
    else:
        text = autostart.desktop_entry(command,
                                       "Icon=%s\n" % (ROOT / "buddy.png"))
        menu = Path.home() / ".local/share/applications/claude-buddy.desktop"
        menu.parent.mkdir(parents=True, exist_ok=True)
        menu.write_text(text, "utf-8")
    path = shortcut_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, "utf-8")
    path.chmod(0o755)


def remove():
    if sys.platform == "win32":
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Remove-Item -ErrorAction SilentlyContinue (Join-Path "
                        "([Environment]::GetFolderPath('Desktop')) "
                        "'Claude Buddy.lnk')"])
        return
    shortcut_path().unlink(missing_ok=True)
    (Path.home() / ".local/share/applications/claude-buddy.desktop").unlink(
        missing_ok=True)
