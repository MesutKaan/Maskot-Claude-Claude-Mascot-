"""Writes preview/jingle.wav and preview PNG frames (works on any OS)."""
import struct
import sys
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from claude_buddy import animation, audio  # noqa: E402


def png(path, width, height, rgb):
    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data)))
    rows = b"".join(b"\0" + rgb[y * width * 3:(y + 1) * width * 3]
                    for y in range(height))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def sheet(times, scale=4, bg=(40, 44, 58)):
    frames = [animation.render(t) for t in times]
    w, h = animation.WIDTH, animation.HEIGHT
    out = bytearray()
    for y in range(h):
        row = bytearray()
        for frame in frames:
            for x in range(w):
                i = (y * w + x) * 4
                r, g, b, a = frame.data[i:i + 4]
                row += bytes((c * a + d * (255 - a)) // 255
                             for c, d in zip((r, g, b), bg)) * scale
        out += row * scale
    return w * scale * len(frames), h * scale, bytes(out)


if __name__ == "__main__":
    folder = ROOT / "preview"
    folder.mkdir(exist_ok=True)
    png(folder / "frames.png", *sheet((0.3, 0.85, 1.9, 2.4)))
    (folder / "jingle.wav").write_bytes(audio.build_wav(0.4))
    print("Yazıldı:", folder)
