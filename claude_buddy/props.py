"""Props the buddy works with before it shows off the result."""
import math

from .sprites import OUTLINE, WHITE, YELLOW, ORANGE, LIGHT

GRAY = (150, 156, 176, 255)
DARK = (74, 78, 98, 255)
BLUE = (96, 170, 236, 255)
GREEN = (110, 196, 110, 255)
PAPER = (246, 238, 220, 255)
WOOD = (150, 92, 48, 255)


def _box(c, x, y, w, h, fill):
    c.rect(x - 1, y - 1, w + 2, h + 2, OUTLINE)
    c.rect(x, y, w, h, fill)


def keyboard(c, t, typing):
    """A keyboard in front of the buddy; keys light up while typing."""
    _box(c, 27, 70, 41, 12, DARK)
    hit = int(t * 14)
    for row in range(3):
        for col in range(9):
            lit = typing and (col * 5 + row * 3 + hit) % 11 == 0
            c.rect(29 + col * 4 + row % 2, 72 + row * 3, 3, 2,
                   YELLOW if lit else GRAY)
    if typing:
        for n, hx in enumerate((30, 57)):
            bob = (hit + n) % 2 * 3
            _box(c, hx, 65 + bob, 7, 5, ORANGE)
        # speech bubble with three dots appearing one by one
        _box(c, 5, 30, 19, 11, WHITE)
        for i in range(int(t * 5) % 4):
            c.rect(8 + i * 5, 34, 3, 3, DARK)


def clapper(c, t, working):
    """A film clapperboard that snaps, plus a running film strip."""
    _box(c, 3, 62, 25, 17, DARK)
    for i in range(3):
        c.rect(6, 67 + i * 4, 19, 1, WHITE)
    lift = 7 if working and int(t * 4) % 2 else 0
    for x in range(25):
        y = 57 - lift * x // 24
        c.rect(3 + x, y - 1, 1, 6, OUTLINE)
        c.rect(3 + x, y, 1, 4, WHITE if (x // 4) % 2 else DARK)
    shift = int(t * 20) % 8
    _box(c, 72, 66, 26, 13, DARK)
    for x in range(72 - shift, 98, 8):
        for dx in range(6):
            if 72 <= x + dx < 98:
                c.rect(x + dx, 69, 1, 7, BLUE)
                if dx < 3:
                    c.rect(x + dx, 67, 1, 1, WHITE)
                    c.rect(x + dx, 77, 1, 1, WHITE)


def easel(c, t, working):
    """A canvas that gets painted, with a moving brush."""
    for x in (5, 25):
        _box(c, x, 74, 2, 8, WOOD)
    _box(c, 2, 50, 28, 24, PAPER)
    done = 1 if not working else min(1, max(0, (t - 0.5) / 1.3))
    rows = int(22 * done)
    for y in range(rows):
        yy = 51 + y
        c.rect(3, yy, 26, 1, BLUE if y < 13 else GREEN)
    if rows > 6:
        c.rect(21, 53, 5, 5, YELLOW)
    if working:
        bx = 4 + int((math.sin(t * 12) + 1) * 11)
        by = 51 + rows
        _box(c, bx, by - 2, 3, 4, ORANGE)
        _box(c, bx + 1, by + 3, 1, 7, WOOD)


def papers(c, t, working):
    """Sheets dropping onto a stack."""
    count = 4 if not working else min(4, int(max(0, t - 0.4) * 3) + 1)
    for i in range(count):
        _box(c, 71 - i % 2 * 2, 74 - i * 5, 24, 3, PAPER)
    if working and count < 4:
        fall = int(((t - 0.4) * 3 % 1) * 30)
        _box(c, 71, 30 + min(fall, 74 - count * 5 - 30), 24, 3, WHITE)


def magnifier(c, t, working):
    """A magnifying glass sweeping across the buddy."""
    cx = 48 + int(math.sin(t * 5) * 22) if working else 16
    cy = 60 + int(math.cos(t * 10) * 3) if working else 64
    for y in range(-10, 11):
        for x in range(-10, 11):
            d = math.hypot(x, y)
            if d <= 7:
                c.put(cx + x, cy + y, (150, 210, 255, 90))
            elif d <= 10:
                c.put(cx + x, cy + y, OUTLINE if d > 9 or d <= 8 else LIGHT)
    for i in range(9):
        _box(c, cx + 7 + i, cy + 7 + i, 2, 2, WOOD)
    c.rect(cx - 4, cy - 4, 3, 2, WHITE)


PROPS = {"message": keyboard, "video": clapper, "image": easel,
         "file": papers, "search": magnifier}
