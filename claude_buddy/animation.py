"""Timeline: turns a moment in time into one rendered frame."""
import math

from .props import PROPS
from .sprites import Canvas, WHITE, YELLOW, draw_mascot, draw_text

WIDTH, HEIGHT = 100, 88
CX, FLOOR = 47, 80
FPS = 30

_SPARKLES = ((14, 34, 0.00), (83, 27, 0.25), (10, 62, 0.50),
             (90, 58, 0.10), (26, 22, 0.65), (72, 74, 0.40))


def _clamp(v):
    return max(0.0, min(1.0, v))


def _glow(canvas, cx, cy, radius, strength):
    for y in range(cy - radius, cy + radius + 1):
        for x in range(cx - radius, cx + radius + 1):
            d = math.hypot(x - cx, y - cy) / radius if radius else 2
            if d <= 1:
                # Stepped rings keep the glow looking like pixel art.
                alpha = (150, 110, 75, 40)[min(3, int(d * 4))]
                canvas.put(x, y, (255, 204, 64, int(alpha * strength)))


def _sparkle(canvas, x, y, phase):
    size = (0, 1, 2, 3, 2, 1)[int(phase * 6) % 6]
    if not size:
        return
    for i in range(-size, size + 1):
        canvas.put(x + i, y, YELLOW)
        canvas.put(x, y + i, YELLOW)
    canvas.put(x, y, WHITE)


def render(t, duration=3.5, text="CODE WRITTEN!", kind="code"):
    """Return the Canvas for time t (seconds) of an animation."""
    # The entrance keeps its pace; only the final pose stretches.
    canvas = Canvas(WIDTH, HEIGHT)

    enter = _clamp(t / 0.45)
    drop = 0
    if enter < 1:  # rise from below and overshoot
        k = enter - 1
        drop = int(round((-(k * k * (2.7 * k + 1.7))) * 40))
    jump = 0
    for start, height, length in ((0.65, 13, 0.45), (1.15, 6, 0.30)):
        if start <= t < start + length:
            jump = int(round(math.sin((t - start) / length * math.pi) * height))
    squash = 2 if (0.45 <= t < 0.6 or 1.10 <= t < 1.18) else 0

    glow = _clamp((t - 0.25) / 0.4)
    if glow:
        pulse = 1 + 0.05 * math.sin(t * 7)
        _glow(canvas, CX, 54, int(32 * min(1, 0.5 + glow / 2) * pulse), glow)

    prop = PROPS.get(kind)
    # With a prop, the buddy works first and celebrates afterwards.
    ready = 2.0 if prop else 0.9
    working = prop is not None and t < ready
    if working:
        jump = 0
    ok = t >= ready
    draw_mascot(canvas, CX, FLOOR + drop - jump, ok=ok,
                happy=ok and t < duration - 0.3, squash=squash)
    if prop and t >= 0.45:
        prop(canvas, t, working)

    if t >= (ready if prop else 1.0):
        for x, y, offset in _SPARKLES:
            _sparkle(canvas, x, y, (t * 1.4 + offset) % 1)

    shown = ready if prop else 1.15
    if t >= shown:
        p = t - shown
        bounce = int(round(8 * math.exp(-p * 9) * math.cos(p * 22)))
        draw_text(canvas, text, WIDTH // 2, 8 + bounce)

    fade = _clamp((duration - t) / 0.35)
    if fade < 1:
        canvas.data[3::4] = bytes(int(a * fade) for a in canvas.data[3::4])
    return canvas
