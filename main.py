"""Deny Everything: The Cat on the Keyboard.

Writes one 1024x1024 PNG to entry.png: a close-up comedy beat that
reads at thumbnail size. An orange tabby sits on a big keyboard, one
paw still planted on the huge red ENTER key, the other raised in
denial, halo tilted, pupils slid sideways. Its speech bubble blames
the mouse; the mouse holds its own ME?! sign. Behind them the
monitor shows the gibberish and the crime already done: SENT X3 to
BOSS + ALL. Six huge text beats, nothing small.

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
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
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
    # Monitor top right, white frame so it pops off the teal wall.
    # Three huge lines only: who got it, the gibberish, sent x3.
    c.rect(532, 30, 468, 330, WHITE)
    c.rect(550, 48, 432, 294, SCREEN)
    c.centred_text(750, 66, "BOSS + ALL", 6, WHITE)
    c.circle(944, 86, 16, RED)
    c.centred_text(766, 132, "ASDF;;;;", 8, SCREEN_GLOW)
    # The crime is already done, three times over.
    c.rect(550, 222, 432, 104, RED)
    c.centred_text(766, 242, "SENT X3!", 9, WHITE)
    c.rect(740, 360, 52, 40, WHITE)
    c.rect(664, 400, 204, 16, WHITE)


def draw_keyboard(c):
    # Keyboard across the whole bottom; big keys, cat sits on top.
    c.polygon([(20, 728), (1004, 728), (1024, 1024), (0, 1024)], (52, 54, 72))
    rows = [
        ("QWERTYUI", 748),
        ("ASDFGHJK", 842),
        ("ZXCVBNM", 936),
    ]
    for letters, y in rows:
        x = 36
        for ch in letters:
            c.rect(x, y, 76, 76, KEY_SHADOW)
            c.rect(x, y - 6, 76, 76, KEY)
            c.centred_text(x + 38, y + 16, ch, 6, INK)
            x += 90
    # Huge red ENTER key bottom right; label clear above the paw.
    c.rect(748, 820, 244, 172, (150, 28, 28))
    c.rect(748, 812, 244, 172, RED)
    c.centred_text(870, 832, "ENTER", 7, WHITE)


def draw_cat(c):
    # Tail curling up the left side, striped, tip pointing right
    # toward the accused mouse.
    c.thick_line(140, 800, 70, 620, 30, CAT)
    c.thick_line(70, 620, 96, 520, 26, CAT)
    for y in (740, 668, 596):
        c.thick_line(64, y, 112, y - 14, 9, CAT_DARK)
    # Body sitting squarely on the keyboard.
    c.ellipse(368, 796, 262, 136, CAT)
    c.ellipse(368, 826, 166, 92, CAT_LIGHT)
    # Right leg stretched to the ENTER key; paw planted low on it
    # so the ENTER label stays fully readable above the toes.
    c.thick_line(552, 806, 818, 952, 44, CAT)
    c.ellipse(870, 950, 96, 42, CAT)
    for dx in (-58, -20, 20, 58):
        c.circle(870 + dx, 918, 19, CAT_LIGHT)
    # Head huge and close-up, clear of bubble and monitor.
    c.polygon([(150, 392), (196, 218), (312, 330)], CAT)
    c.polygon([(428, 330), (544, 218), (590, 392)], CAT)
    c.polygon([(186, 362), (212, 262), (284, 332)], PINK)
    c.polygon([(456, 332), (528, 262), (554, 362)], PINK)
    c.ellipse(370, 512, 248, 226, CAT)
    for x in (302, 370, 438):
        c.thick_line(x, 306, x, 368, 11, CAT_DARK)
    c.ellipse(370, 632, 138, 90, CAT_LIGHT)
    # Wide innocent eyes straight at the viewer, pupils slid
    # sideways toward the mouse it is blaming.
    for cx in (276, 464):
        c.ellipse(cx, 506, 60, 72, WHITE)
        c.ellipse(cx + 16, 514, 33, 46, INK)
        c.circle(cx + 2, 488, 12, WHITE)
        c.circle(cx + 30, 540, 7, WHITE)
    # Raised slanted eyebrows: caught, denying everything.
    c.thick_line(216, 414, 328, 392, 11, INK)
    c.thick_line(524, 414, 412, 392, 11, INK)
    c.polygon([(344, 596), (396, 596), (370, 626)], PINK)
    c.ring(370, 672, 28, 32, 10, INK)
    for dy in (-22, 0, 22):
        c.thick_line(244, 624 + dy, 92, 604 + dy * 2, 5, WHITE)
        c.thick_line(496, 624 + dy, 648, 604 + dy * 2, 5, WHITE)
    # Raised denying paw in front, palm out.
    c.thick_line(196, 700, 112, 552, 44, CAT)
    c.circle(106, 516, 66, CAT)
    c.ellipse(106, 532, 34, 28, PINK)
    for dx, dy in [(-46, -36), (-16, -56), (16, -56), (46, -36)]:
        c.circle(106 + dx, 516 + dy, 17, CAT_LIGHT)
    # Tilted halo, fully visible against the teal wall.
    c.ring(414, 222, 92, 25, 11, GOLD)


def draw_mouse(c):
    # The accused: a small grey mouse on the desk, holding its own
    # denial sign. Double denial is the twist that sticks.
    c.thick_line(928, 668, 992, 716, 9, PINK)
    c.ellipse(855, 700, 82, 58, (150, 152, 168))
    c.ellipse(855, 716, 44, 32, (205, 207, 218))
    c.circle(792, 540, 34, GREY)
    c.circle(918, 540, 34, GREY)
    c.circle(792, 540, 18, PINK)
    c.circle(918, 540, 18, PINK)
    c.ellipse(855, 632, 96, 84, (150, 152, 168))
    c.ellipse(855, 668, 56, 42, WHITE)
    for cx in (822, 888):
        c.ellipse(cx, 616, 22, 28, WHITE)
        c.ellipse(cx - 6, 620, 12, 17, INK)
        c.circle(cx - 10, 608, 5, WHITE)
    c.thick_line(800, 574, 842, 564, 7, INK)
    c.thick_line(910, 574, 868, 564, 7, INK)
    c.circle(855, 656, 11, PINK)
    c.ring(855, 686, 13, 15, 6, INK)
    for dy in (-12, 10):
        c.thick_line(806, 660 + dy, 726, 648 + dy * 2, 4, WHITE)
        c.thick_line(904, 660 + dy, 984, 648 + dy * 2, 4, WHITE)
    # Sign on a stick, paws up holding it.
    c.rect(848, 520, 14, 58, DESK_DARK)
    c.rect(736, 428, 238, 96, WHITE)
    c.centred_text(855, 444, "ME?!", 8, RED)
    c.circle(762, 574, 20, (150, 152, 168))
    c.circle(948, 574, 20, (150, 152, 168))


def draw_extras(c):
    # Speech bubble: the whole denial in two huge lines.
    c.ellipse(252, 108, 240, 98, WHITE)
    c.polygon([(330, 184), (386, 268), (262, 196)], WHITE)
    c.centred_text(252, 44, "NOT ME!", 9, INK)
    c.centred_text(252, 128, "THE MOUSE!", 6, RED)


def render():
    # Deep teal wall: the orange cat, white bubble and red keys
    # all pop at thumbnail size.
    c = Canvas(W, H, (16, 64, 78))
    c.rect(0, 700, W, 324, DESK)
    c.rect(0, 700, W, 16, DESK_DARK)
    draw_keyboard(c)
    draw_mouse(c)
    draw_cat(c)
    # Monitor and bubble last so no ear or tail clips their text.
    draw_monitor(c)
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
