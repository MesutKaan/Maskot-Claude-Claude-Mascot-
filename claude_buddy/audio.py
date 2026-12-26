"""Original chiptune jingle, synthesised with the standard library."""
import io
import shutil
import struct
import subprocess
import sys
import wave

RATE = 22050


def _square(freq, seconds, amp, duty=0.5, decay=3.0):
    n = int(RATE * seconds)
    out = []
    for i in range(n):
        env = min(1.0, i / 60) * max(0.0, 1 - i / n) ** (1 / decay)
        value = 1.0 if (i * freq / RATE) % 1 < duty else -1.0
        out.append(value * amp * env)
    return out


def build_wav(volume=0.5):
    """Return WAV bytes: a rising run, a held note and a sparkle (~1.7 s)."""
    volume = max(0.0, min(1.0, volume))
    samples = []
    for freq in (587.33, 739.99, 880.00, 1174.66):  # D5 F#5 A5 D6
        samples += _square(freq, 0.11, 0.5, duty=0.25)
    samples += [0.0] * int(RATE * 0.04)
    samples += _square(987.77, 0.12, 0.5)            # B5
    samples += _square(1479.98, 0.40, 0.5, decay=1.5)  # F#6
    for i, freq in enumerate((2349.32, 2959.96, 3520.0, 4698.63,
                              3520.0, 4698.63)):
        samples += _square(freq, 0.07, 0.28 * (1 - i * 0.1), duty=0.125)
    samples += _square(4698.63, 0.22, 0.14, duty=0.125, decay=1.0)

    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(struct.pack(
            "<%dh" % len(samples),
            *(int(s * volume * 32000) for s in samples)))
    return buf.getvalue()


def play(volume, folder):
    """Play without blocking, using what each system already has."""
    path = folder / ("jingle_%d.wav" % int(volume * 100))
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(build_wav(volume))
    if sys.platform == "win32":
        import winsound
        winsound.PlaySound(str(path), winsound.SND_FILENAME
                           | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        return
    for player in ("afplay", "paplay", "pw-play", "aplay"):
        if shutil.which(player):
            subprocess.Popen([player, str(path)], stdout=subprocess.DEVNULL,
                             stderr=subprocess.DEVNULL)
            return
