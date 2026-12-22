"""Makes the mascot icon and a 'Claude Buddy' shortcut on the desktop."""
import os
import struct
import subprocess
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from claude_buddy import launch  # noqa: E402
from claude_buddy.sprites import Canvas, draw_mascot  # noqa: E402


def make_icon(path, size=256, scale=5):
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
    # An .ico file may hold a PNG directly; width/height 0 means 256.
    path.write_bytes(struct.pack("<3H4B2H2I", 0, 1, 1, 0, 0, 0, 0, 1, 32,
                                 len(png), 22) + png)


SCRIPT = """
$desktop = [Environment]::GetFolderPath('Desktop')
$link = (New-Object -ComObject WScript.Shell).CreateShortcut("$desktop\\Claude Buddy.lnk")
$link.TargetPath = $env:BUDDY_EXE
$link.Arguments = $env:BUDDY_ARGS
$link.WorkingDirectory = $env:BUDDY_DIR
$link.IconLocation = $env:BUDDY_ICON
$link.Save()
"""


def main():
    icon = ROOT / "buddy.ico"
    make_icon(icon)
    program, *args = launch.command()
    # Paths travel in environment variables, so spaces need no escaping.
    env = dict(os.environ, BUDDY_EXE=program,
               BUDDY_ARGS=subprocess.list2cmdline(args + ["--settings"]),
               BUDDY_DIR=str(ROOT), BUDDY_ICON=str(icon))
    subprocess.run(["powershell", "-NoProfile", "-Command", SCRIPT],
                   env=env, check=True)
    print("Masaüstüne 'Claude Buddy' kısayolu eklendi.")


if __name__ == "__main__":
    main()
