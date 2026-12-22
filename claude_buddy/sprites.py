"""Pixel art: a tiny RGBA canvas, the mascot and the bitmap font."""

OUTLINE = (58, 30, 22, 255)
ORANGE = (240, 128, 52, 255)
LIGHT = (255, 166, 84, 255)
SHADE = (200, 92, 40, 255)
EYE = (28, 16, 14, 255)
WHITE = (255, 255, 255, 255)
BLUSH = (255, 108, 96, 255)
YELLOW = (255, 214, 66, 255)


class Canvas:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.data = bytearray(width * height * 4)  # RGBA, straight alpha

    def put(self, x, y, color):
        if not (0 <= x < self.width and 0 <= y < self.height):
            return
        i = (y * self.width + x) * 4
        r, g, b, a = color
        under = self.data[i + 3]
        if a >= 255 or under == 0:
            self.data[i:i + 4] = bytes((r, g, b, a))
            return
        rest = under * (255 - a) // 255
        out = a + rest
        if out:
            for k, c in enumerate((r, g, b)):
                self.data[i + k] = (c * a + self.data[i + k] * rest) // out
            self.data[i + 3] = out

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.put(xx, yy, color)


def _outlined(canvas, cells, ox, oy):
    """Draw {(x, y): color} with a one-pixel dark outline around it."""
    for x, y in cells:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + dx, y + dy) not in cells:
                canvas.put(ox + x + dx, oy + y + dy, OUTLINE)
    for (x, y), color in cells.items():
        canvas.put(ox + x, oy + y, color)


def _block(cells, x, y, w, h, color):
    for yy in range(y, y + h):
        for xx in range(x, x + w):
            cells[(xx, yy)] = color


# The OK hand: o = orange, l = light. The gap inside the ring is see-through.
OK_HAND = (
    "......ll.",
    "...ll.oo.",
    "...oo.oo.",
    ".llooloo.",
    "lo..ooooo",
    "o....oooo",
    "o....oooo",
    "oo..oooo.",
    ".oooooo..",
)

BODY_W, BODY_H = 30, 24


def draw_mascot(canvas, cx, feet_y, ok=False, happy=False, squash=0):
    """Draw the buddy centred on cx with its feet standing on feet_y."""
    w = BODY_W + squash * 2
    h = BODY_H - squash
    left = cx - w // 2
    top = feet_y - 6 - h

    legs = {}
    for lx in (3, 9, w - 12, w - 6):
        _block(legs, lx, 0, 3, 6, SHADE)
    _outlined(canvas, legs, left, feet_y - 6)

    body = {}
    _block(body, 0, 0, w, h, ORANGE)
    _block(body, 1, 1, w - 2, 2, LIGHT)
    _block(body, 0, h - 3, w, 3, SHADE)
    for corner in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        del body[corner]
    _outlined(canvas, body, left, top)

    arm_y = top + h // 2
    left_arm = {}
    _block(left_arm, 0, 0, 5, 6, ORANGE)
    _block(left_arm, 0, 4, 5, 2, SHADE)
    _outlined(canvas, left_arm, left - 5, arm_y)

    if ok:
        arm = {}
        _block(arm, 0, 3, 5, 5, ORANGE)
        _block(arm, 3, 0, 4, 6, ORANGE)
        _outlined(canvas, arm, left + w, arm_y - 6)
        hand = {(x, y): LIGHT if ch == "l" else ORANGE
                for y, row in enumerate(OK_HAND)
                for x, ch in enumerate(row) if ch != "."}
        _outlined(canvas, hand, left + w + 2, arm_y - 15)
    else:
        right_arm = {}
        _block(right_arm, 0, 0, 5, 6, ORANGE)
        _block(right_arm, 0, 4, 5, 2, SHADE)
        _outlined(canvas, right_arm, left + w, arm_y)

    eye_y = top + 7
    for ex in (cx - 8, cx + 5):
        if happy:  # ^ ^ eyes
            for dx, dy in ((0, 2), (0, 1), (1, 0), (2, 1), (2, 2)):
                canvas.put(ex + dx, eye_y + dy, EYE)
        else:
            canvas.rect(ex, eye_y, 3, 5, EYE)
            canvas.put(ex, eye_y, WHITE)
    for bx in (cx - 12, cx + 9):
        canvas.rect(bx, eye_y + 6, 3, 2, BLUSH)
    for dx, dy in ((-2, 0), (-1, 1), (0, 1), (1, 1), (2, 0)):
        canvas.put(cx + dx, eye_y + 7 + dy, EYE)


# 5x7 font; each string is one glyph, rows separated by spaces.
_FONT = {
    "A": "01110 10001 10001 11111 10001 10001 10001",
    "B": "11110 10001 11110 10001 10001 10001 11110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "D": "11110 10001 10001 10001 10001 10001 11110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "F": "11111 10000 10000 11110 10000 10000 10000",
    "G": "01110 10001 10000 10111 10001 10001 01110",
    "H": "10001 10001 10001 11111 10001 10001 10001",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100",
    "K": "10001 10010 10100 11000 10100 10010 10001",
    "L": "10000 10000 10000 10000 10000 10000 11111",
    "M": "10001 11011 10101 10101 10001 10001 10001",
    "N": "10001 11001 10101 10011 10001 10001 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "P": "11110 10001 10001 11110 10000 10000 10000",
    "Q": "01110 10001 10001 10001 10101 10010 01101",
    "R": "11110 10001 10001 11110 10100 10010 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "U": "10001 10001 10001 10001 10001 10001 01110",
    "V": "10001 10001 10001 10001 10001 01010 00100",
    "W": "10001 10001 10001 10101 10101 11011 10001",
    "X": "10001 10001 01010 00100 01010 10001 10001",
    "Y": "10001 10001 01010 00100 00100 00100 00100",
    "Z": "11111 00001 00010 00100 01000 10000 11111",
    "0": "01110 10001 10011 10101 11001 10001 01110",
    "1": "00100 01100 00100 00100 00100 00100 01110",
    "2": "01110 10001 00001 00110 01000 10000 11111",
    "3": "11110 00001 00001 01110 00001 00001 11110",
    "4": "00010 00110 01010 10010 11111 00010 00010",
    "5": "11111 10000 11110 00001 00001 10001 01110",
    "6": "00110 01000 10000 11110 10001 10001 01110",
    "7": "11111 00001 00010 00100 01000 01000 01000",
    "8": "01110 10001 10001 01110 10001 10001 01110",
    "9": "01110 10001 10001 01111 00001 00010 01100",
    "!": "00100 00100 00100 00100 00100 00000 00100",
    "?": "01110 10001 00001 00110 00100 00000 00100",
    " ": "00000 00000 00000 00000 00000 00000 00000",
}

MAX_TEXT = 15


def draw_text(canvas, text, cx, y, color=YELLOW):
    text = "".join(c for c in text.upper() if c in _FONT)[:MAX_TEXT]
    cells = {}
    for n, char in enumerate(text):
        for row, bits in enumerate(_FONT[char].split()):
            for col, bit in enumerate(bits):
                if bit == "1":
                    cells[(n * 6 + col, row)] = color
    width = len(text) * 6 - 1
    # Include diagonals so the lettering gets a solid game-style border.
    for x, yy in cells:
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1, 2):
                canvas.put(cx - width // 2 + x + dx, y + yy + dy, OUTLINE)
    for (x, yy), c in cells.items():
        canvas.put(cx - width // 2 + x, y + yy, c)
