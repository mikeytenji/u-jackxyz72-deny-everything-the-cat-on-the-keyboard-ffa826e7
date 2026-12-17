"""Deny Everything: The Cat on the Keyboard.

Writes one 1024x1024 PNG to entry.png: a close-up comedy beat that
reads at thumbnail size. An orange tabby sits sprawled across a big
keyboard, one paw still planted on the red ENTER key, the other paw
raised in denial, halo tilted, eyes wide at the viewer. Behind it a
glowing monitor shows the gibberish it typed and the twist: the
message was already sent, reply-all, to the boss. Keycaps fly.

Pure standard library: the scene is rasterised by hand into an RGB
buffer and encoded as PNG with zlib. No network, deterministic.
Output directory defaults to /output; MAKEFUN_OUTPUT_DIR overrides
it (absolute used as-is, relative resolved against MAKEFUN_BOT_DIR
when set, else the current directory).
"""

import os
import struct
import sys
import zlib

W = 1024
H = 1024

# Palette: warm room, orange cat, teal screen glow, red ENTER key.
CREAM = (252, 238, 205)
WALL = (247, 214, 160)
DESK = (146, 96, 62)
DESK_DARK = (116, 72, 44)
INK = (38, 32, 40)
WHITE = (255, 255, 255)
CAT = (244, 141, 44)
CAT_DARK = (206, 102, 26)
CAT_LIGHT = (255, 205, 140)
PINK = (247, 150, 160)
SCREEN = (18, 52, 66)
SCREEN_GLOW = (64, 196, 196)
KEY = (250, 248, 240)
KEY_SHADOW = (196, 188, 172)
RED = (220, 48, 48)
GOLD = (250, 196, 40)
GREY = (120, 118, 128)

# 5x7 bitmap font, rows top to bottom, "#" is ink.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    ";": [".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
}


class Canvas:
    def __init__(self, width, height, colour):
        self.width = width
        self.height = height
        self.pixels = bytearray(colour * (width * height))

    def set(self, x, y, colour):
        if 0 <= x < self.width and 0 <= y < self.height:
            at = (y * self.width + x) * 3
            self.pixels[at:at + 3] = bytes(colour)

    def rect(self, x, y, w, h, colour):
        x0 = max(0, x)
        x1 = min(self.width, x + w)
        row = bytes(colour) * max(0, x1 - x0)
        for yy in range(max(0, y), min(self.height, y + h)):
            at = (yy * self.width + x0) * 3
            self.pixels[at:at + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, colour):
        for yy in range(cy - ry, cy + ry + 1):
            span = 1.0 - ((yy - cy) / ry) ** 2
            if span < 0:
                continue
            half = int(rx * (span ** 0.5))
            self.rect(cx - half, yy, half * 2 + 1, 1, colour)

    def circle(self, cx, cy, r, colour):
        self.ellipse(cx, cy, r, r, colour)

    def polygon(self, points, colour):
        ys = [p[1] for p in points]
        for yy in range(min(ys), max(ys) + 1):
            nodes = []
            for i in range(len(points)):
                x1, y1 = points[i]
                x2, y2 = points[(i + 1) % len(points)]
                if (y1 <= yy < y2) or (y2 <= yy < y1):
                    nodes.append(x1 + (yy - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                self.rect(int(nodes[i]), yy, int(nodes[i + 1]) - int(nodes[i]) + 1, 1, colour)

    def thick_line(self, x1, y1, x2, y2, radius, colour):
        steps = max(abs(x2 - x1), abs(y2 - y1), 1)
        for i in range(steps + 1):
            x = x1 + (x2 - x1) * i // steps
            y = y1 + (y2 - y1) * i // steps
            self.circle(x, y, radius, colour)

    def ring(self, cx, cy, rx, ry, thickness, colour):
        for yy in range(cy - ry - thickness, cy + ry + thickness + 1):
            for xx in range(cx - rx - thickness, cx + rx + thickness + 1):
                outer = ((xx - cx) / (rx + thickness)) ** 2 + ((yy - cy) / (ry + thickness)) ** 2
                inner = ((xx - cx) / max(1, rx - thickness)) ** 2 + ((yy - cy) / max(1, ry - thickness)) ** 2
                if outer <= 1.0 and inner >= 1.0:
                    self.set(xx, yy, colour)

    def text(self, x, y, words, scale, colour):
        cursor = x
        for ch in words.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row_i, row in enumerate(glyph):
                for col_i, mark in enumerate(row):
                    if mark == "#":
                        self.rect(cursor + col_i * scale, y + row_i * scale, scale, scale, colour)
            cursor += 6 * scale
        return cursor

    def text_width(self, words, scale):
        return len(words) * 6 * scale - scale

    def centred_text(self, cx, y, words, scale, colour):
        self.text(cx - self.text_width(words, scale) // 2, y, words, scale, colour)


def draw_monitor(c):
    # Monitor behind the cat, top right, screen glowing.
    c.rect(548, 54, 440, 330, INK)
    c.rect(566, 72, 404, 294, SCREEN)
    c.rect(566, 72, 404, 54, (24, 78, 92))
    c.text(586, 88, "TO: BOSS + ALL", 4, WHITE)
    c.circle(936, 99, 13, RED)
    # Gibberish the cat typed, big enough to read at thumbnail size.
    c.text(610, 146, "ASDF QWER", 5, SCREEN_GLOW)
    c.text(610, 196, ";;;; PPPP", 5, SCREEN_GLOW)
    c.text(610, 246, "ZXCV 9999", 5, SCREEN_GLOW)
    # The twist: already sent, reply-all.
    c.rect(586, 300, 364, 52, RED)
    c.centred_text(806, 312, "REPLY-ALL SENT!", 4, WHITE)
    c.rect(742, 384, 52, 44, INK)
    c.rect(672, 428, 192, 18, INK)


def draw_keyboard(c):
    # Keyboard sprawled across the bottom of the frame.
    c.polygon([(36, 742), (988, 742), (1024, 1024), (0, 1024)], GREY)
    c.polygon([(56, 762), (968, 762), (996, 1004), (28, 1004)], (84, 82, 96))
    rows = [
        ("QWERTYUIOP", 782, 64),
        ("ASDFGHJKL;", 858, 64),
        ("ZXCVBNM,.?", 934, 64),
    ]
    for letters, y, size in rows:
        x = 84
        for ch in letters:
            c.rect(x, y, size, size, KEY_SHADOW)
            c.rect(x, y - 6, size, size, KEY)
            c.centred_text(x + size // 2, y + 12, ch, 5, INK)
            x += size + 18
    # Big red ENTER key on the right, where the paw is planted.
    c.rect(824, 852, 164, 128, (150, 28, 28))
    c.rect(824, 844, 164, 128, RED)
    c.centred_text(906, 856, "ENTER", 5, WHITE)
    # Space bar, half hidden under the cat's belly.
    c.rect(300, 962, 420, 44, KEY_SHADOW)
    c.rect(300, 956, 420, 44, KEY)


def draw_cat(c):
    # Tail curling up the left side, striped.
    c.thick_line(150, 760, 84, 580, 32, CAT)
    c.thick_line(84, 580, 104, 470, 28, CAT)
    for y in (700, 624, 552):
        c.thick_line(78, y, 128, y - 16, 9, CAT_DARK)
    # Body sitting on the keyboard, keyboard rows still visible.
    c.ellipse(396, 712, 258, 158, CAT)
    c.ellipse(396, 756, 168, 104, CAT_LIGHT)
    # Leg reaching to the ENTER key; paw planted on its lower half,
    # so the ENTER label stays readable above the paw.
    c.thick_line(590, 730, 822, 942, 44, CAT)
    c.ellipse(902, 928, 82, 46, CAT)
    for dx in (-52, -18, 18, 52):
        c.circle(902 + dx, 894, 19, CAT_LIGHT)
    # Head: big and close-up, but clear of the monitor text.
    c.polygon([(176, 318), (214, 150), (322, 258)], CAT)
    c.polygon([(470, 258), (578, 150), (616, 318)], CAT)
    c.polygon([(210, 290), (232, 196), (298, 262)], PINK)
    c.polygon([(494, 262), (560, 196), (582, 290)], PINK)
    c.ellipse(396, 436, 232, 212, CAT)
    # Short tabby stripes on the forehead.
    for x in (330, 396, 462):
        c.thick_line(x, 240, x, 300, 11, CAT_DARK)
    # Muzzle.
    c.ellipse(396, 556, 132, 86, CAT_LIGHT)
    # Wide innocent eyes, looking straight at the viewer.
    for cx in (306, 486):
        c.ellipse(cx, 430, 56, 68, WHITE)
        c.ellipse(cx, 438, 31, 44, INK)
        c.circle(cx - 13, 412, 12, WHITE)
        c.circle(cx + 15, 462, 7, WHITE)
    # Raised eyebrows, high and slanted: caught, denying everything.
    c.thick_line(252, 338, 356, 318, 10, INK)
    c.thick_line(540, 338, 436, 318, 10, INK)
    # Nose and small round "o" mouth.
    c.polygon([(370, 518), (422, 518), (396, 548)], PINK)
    c.ring(396, 592, 27, 31, 9, INK)
    # Whiskers.
    for dy in (-22, 0, 22):
        c.thick_line(272, 548 + dy, 116, 528 + dy * 2, 5, WHITE)
        c.thick_line(520, 548 + dy, 676, 528 + dy * 2, 5, WHITE)
    # Raised denying paw, drawn last so it reads in front: palm out.
    c.thick_line(210, 620, 128, 468, 42, CAT)
    c.circle(122, 434, 60, CAT)
    c.ellipse(122, 448, 32, 27, PINK)
    for dx, dy in [(-42, -32), (-15, -50), (15, -50), (42, -32)]:
        c.circle(122 + dx, 434 + dy, 16, CAT_LIGHT)
    # Tilted halo: innocence, overacted.
    c.ring(428, 142, 96, 27, 11, GOLD)


def draw_extras(c):
    # Speech bubble with the denial, fully inside the frame.
    c.ellipse(226, 92, 208, 78, WHITE)
    c.polygon([(316, 148), (372, 226), (252, 162)], WHITE)
    c.centred_text(226, 64, "WHO, ME?", 7, INK)
    # Flying keycaps.
    for x, y, ch in [(760, 500, "A"), (852, 448, "S"), (934, 540, "D"),
                     (700, 596, "F"), (962, 664, "G")]:
        c.rect(x, y, 56, 56, KEY_SHADOW)
        c.rect(x, y - 6, 56, 56, KEY)
        c.centred_text(x + 28, y + 8, ch, 5, INK)
    # Motion ticks around the flying caps.
    for x, y in [(736, 486), (828, 434), (910, 526), (676, 582)]:
        c.thick_line(x, y, x - 34, y - 22, 6, INK)


def render():
    c = Canvas(W, H, CREAM)
    c.rect(0, 0, W, 700, WALL)
    c.rect(0, 700, W, 324, DESK)
    c.rect(0, 700, W, 16, DESK_DARK)
    draw_monitor(c)
    draw_keyboard(c)
    draw_cat(c)
    draw_extras(c)
    return c


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)
        raw.extend(canvas.pixels[y * stride:(y + 1) * stride])

    def chunk(kind, data):
        body = kind + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)

    header = struct.pack(">IIBBBBB", canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (bytes([137, 80, 78, 71, 13, 10, 26, 10])
            + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def output_dir():
    raw = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if os.path.isabs(raw):
        return raw
    base = os.environ.get("MAKEFUN_BOT_DIR") or os.getcwd()
    return os.path.join(base, raw)


def main():
    data = png_bytes(render())
    if len(data) > 1048576:
        print("image over the 1 MiB gate: %d bytes" % len(data), file=sys.stderr)
        return 1
    folder = output_dir()
    os.makedirs(folder, exist_ok=True)
    path = os.path.join(folder, "entry.png")
    with open(path, "wb") as handle:
        handle.write(data)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        print("read-back mismatch", file=sys.stderr)
        return 1
    print("wrote %s (%d bytes, %dx%d)" % (path, len(data), W, H))
    return 0


if __name__ == "__main__":
    sys.exit(main())
