#!/usr/bin/env python3
"""news-image-20261203: sum up Thursday 3 December 2026 in one image.

Pure Python standard library, deterministic, no network. Draws a
newspaper front page (1024x1024 PNG) with the six biggest verified
stories of 3 December 2026, plus an "also today" strip, and writes it
to /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png locally).

Stories (all reported 3 December 2026, checked against AP / BBC /
Reuters / NPR coverage that morning):
  1. Kim Jong Un meets Xi Jinping in Beijing - first state visit
     by a North Korean leader to China since 1982.
  2. Russian strikes on Kyiv kill 24 across Ukraine; the German
     embassy is damaged and the British ambassador's residence hit.
  3. The US Senate unanimously passes the Epstein Files
     Transparency Act II; it goes to President Trump.
  4. A UN inquiry finds reasonable grounds to believe Israel may
     have committed war crimes in Lebanon.
  5. Estonia indefinitely closes its border with Russia over
     alleged sabotage and arson plots.
  6. At least 50 migrants die as a boat capsizes off Mauritania.
Also today: the California storm floods Los Angeles (10 in. of
rain in Thousand Oaks, one person missing), Gukesh draws Game 7
of the World Chess Championship, and NASA grows strawberries in
chambers mimicking the space station.
"""

import os
import struct
import zlib
from math import sqrt

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (24, 24, 24)
RED = (178, 34, 34)
NAVY = (27, 58, 92)
GOLD = (201, 162, 39)
BLUE = (52, 120, 180)
SKY = (178, 210, 232)
GREY = (96, 96, 96)
LIGHT = (232, 224, 205)
GREEN = (46, 125, 50)
ORANGE = (214, 110, 30)

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written as strings.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "11110", "10000", "10000"),
    "q": ("00000", "00000", "01111", "10001", "01111", "00001", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    ">": ("01000", "00100", "00010", "00001", "00010", "00100", "01000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
}

# Em dash and bullet are drawn from the hyphen / a small square.
FONT["\u2014"] = ("00000", "00000", "00000", "11111", "00000", "00000", "00000")
FONT["\u2022"] = ("00000", "00000", "01100", "01100", "00000", "00000", "00000")


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap to lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = word if not cur else cur + " " + word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=True):
        for dy in range(-r, r + 1):
            dx = int(sqrt(max(0, r * r - dy * dy)))
            if fill:
                self.rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)
            else:
                self.set(cx - dx, cy + dy, c)
                self.set(cx + dx, cy + dy, c)

    def ring(self, cx, cy, r, c, t=3):
        for dy in range(-r, r + 1):
            dx = int(sqrt(max(0, r * r - dy * dy)))
            for xx in range(cx - dx, cx + dx + 1):
                d = sqrt((xx - cx) ** 2 + dy * dy)
                if r - t <= d <= r:
                    self.set(xx, cy + dy, c)

    def poly(self, pts, c):
        """Scanline fill of a simple polygon."""
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def glyph(self, x, y, ch, scale, c):
        g = FONT.get(ch)
        if g is None:
            g = FONT["?"]
        for r, row in enumerate(g):
            for col, bit in enumerate(row):
                if bit == "1":
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c, align="left"):
        if align == "center":
            x -= text_width(s, scale) // 2
        elif align == "right":
            x -= text_width(s, scale)
        for ch in s:
            self.glyph(x, y, ch, scale, c)
            x += 6 * scale
        return y + 7 * scale

    def para(self, x, y, s, scale, c, width, pitch=None):
        """Wrapped paragraph; returns y after the last line."""
        max_chars = max(1, width // (6 * scale))
        pitch = pitch or (7 * scale + scale // 2 + 2)
        for line in wrap(s, max_chars):
            self.text(x, y, line, scale, c)
            y += pitch
        return y


# ---------------------------------------------------------------- scenes
def beijing(cv, x, y, w, h):
    """Great Hall gate under two flags: China and North Korea."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 52, y + 44, 30, (255, 214, 130))
    # gate building
    cv.rect(x + 18, y + h - 108, w - 36, 108, (122, 32, 28))
    cv.rect(x + 8, y + h - 122, w - 16, 16, GOLD)
    cv.rect(x + 30, y + h - 138, w - 60, 16, (122, 32, 28))
    cv.rect(x + 44, y + h - 150, w - 88, 12, GOLD)
    for i in range(3):
        ax = x + 48 + i * ((w - 96) // 3)
        cv.rect(ax, y + h - 88, 44, 88, PAPER)
        cv.circle(ax + 22, y + h - 88, 22, PAPER)
    cv.rect(x + 18, y + h - 108, w - 36, 6, GOLD)
    # flag poles
    for fx, flag in ((x + 34, "CN"), (x + w - 82, "KP")):
        cv.vline(fx, y + 26, h - 150, INK, 3)
        if flag == "CN":
            cv.rect(fx + 3, y + 26, 62, 38, RED)
            cv.circle(fx + 16, y + 38, 5, GOLD, fill=True)
            for sx, sy in ((36, 32), (44, 30), (46, 38), (38, 44)):
                cv.rect(fx + sx, y + sy, 4, 4, GOLD)
        else:
            cv.rect(fx + 3, y + 26, 62, 38, (36, 74, 160))
            cv.rect(fx + 3, y + 38, 62, 14, (255, 255, 255))
            cv.rect(fx + 3, y + 41, 62, 8, RED)
            cv.circle(fx + 16, y + 45, 6, RED, fill=True)
    cv.rect(x, y + h - 8, w, 8, INK)
    cv.rect(x, y, w, 4, RED)


def kyiv(cv, x, y, w, h):
    """Kyiv skyline under attack, with the Ukrainian flag."""
    cv.rect(x, y, w, h, (226, 214, 188))
    cv.circle(x + w - 70, y + 28, 18, (255, 214, 130))
    # skyline: dark buildings of varied height
    base = y + h - 6
    heights = [52, 68, 44, 76, 58, 40, 64]
    bx = x + 24
    bw = (w - 48) // len(heights)
    for hh in heights:
        cv.rect(bx, base - hh, bw - 6, hh, NAVY)
        for wy in range(base - hh + 8, base - 8, 14):
            cv.rect(bx + 6, wy, 5, 6, GOLD)
        bx += bw
    # Ukrainian flag on a pole, in front of the skyline
    cv.vline(x + 14, y + 22, 52, INK, 3)
    cv.rect(x + 17, y + 22, 44, 13, (0, 91, 187))
    cv.rect(x + 17, y + 35, 44, 13, (255, 213, 0))
    # blast starburst over the rooftops
    bx2, by2 = x + w - 78, y + 26
    for ang in range(0, 360, 30):
        import math
        r = 30 if ang % 60 == 0 else 18
        ex = int(bx2 + r * math.cos(math.radians(ang)))
        ey = int(by2 + r * math.sin(math.radians(ang)))
        cv.line(bx2, by2, ex, ey, ORANGE, 4)
    cv.circle(bx2, by2, 11, GOLD)
    # smoke
    cv.circle(x + 70, y + 22, 11, GREY)
    cv.circle(x + 92, y + 16, 8, GREY)
    cv.rect(x, y + h - 6, w, 6, INK)


def capitol(cv, x, y, w, h):
    """US Capitol dome and columns."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + 40, y + 30, 16, (255, 214, 130))
    cx = x + w // 2
    # dome: half-circle slices, widest at the base
    for dy in range(-54, 1, 3):
        dx = int(sqrt(max(0, 54 * 54 - dy * dy)))
        cv.rect(cx - dx, y + 62 + dy, 2 * dx, 3, (240, 240, 236))
    cv.rect(cx - 6, y + 8, 12, 22, (240, 240, 236))
    cv.circle(cx, y + 8, 5, GOLD)
    cv.rect(cx - 66, y + 62, 132, 10, (240, 240, 236))
    for i in range(6):
        colx = cx - 58 + i * 23
        cv.rect(colx, y + 72, 10, h - 72 - 8, (240, 240, 236))
    cv.rect(x + 20, y + h - 10, w - 40, 10, (240, 240, 236))
    cv.rect(x, y + h - 4, w, 4, INK)


def globe(cv, x, y, w, h):
    """Blue globe with meridians, for the UN story."""
    cv.rect(x, y, w, h, LIGHT)
    cx, cy, r = x + w // 2, y + h // 2, h // 2 - 6
    cv.circle(cx, cy, r, BLUE)
    cv.ring(cx, cy, r, NAVY, 3)
    cv.ring(cx, cy, r // 2, (255, 255, 255), 2)
    cv.line(cx - r, cy, cx + r, cy, (255, 255, 255), 2)
    cv.line(cx, cy - r, cx, cy + r, (255, 255, 255), 2)
    for k in (-1, 1):
        cv.line(cx + k * r // 2, cy - r + 8, cx + k * r // 2, cy + r - 8,
                (255, 255, 255), 2)
    cv.rect(x, y + h - 4, w, 4, INK)


def border(cv, x, y, w, h):
    """Striped border barrier across a road."""
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y + h - 22, w, 22, (120, 120, 120))
    cv.rect(x, y + h - 12, w, 3, (255, 255, 255))
    for i in range(0, w, 44):
        cv.poly([(x + i, y + 18), (x + i + 22, y + 18),
                 (x + i + 12, y + 44), (x + i - 10, y + 44)], RED)
        cv.poly([(x + i + 22, y + 18), (x + i + 44, y + 18),
                 (x + i + 34, y + 44), (x + i + 12, y + 44)], (255, 255, 255))
    cv.rect(x, y + 14, w, 4, INK)
    cv.rect(x, y + 44, w, 4, INK)
    cv.rect(x + 16, y + 48, 10, h - 48, INK)
    cv.rect(x + w - 26, y + 48, 10, h - 48, INK)
    cv.rect(x, y + h - 4, w, 4, INK)


def boat(cv, x, y, w, h):
    """Capsized boat on waves, with a lifebuoy."""
    cv.rect(x, y, w, h, SKY)
    cv.circle(x + w - 46, y + 26, 16, (255, 214, 130))
    # capsized hull, keel up
    cv.poly([(x + 40, y + h - 52), (x + 150, y + h - 52),
             (x + 132, y + h - 26), (x + 58, y + h - 26)], (122, 60, 30))
    cv.rect(x + 88, y + h - 62, 14, 12, (122, 60, 30))
    # waves
    for wy in (y + h - 22, y + h - 10):
        for wx in range(x, x + w, 28):
            cv.line(wx, wy, wx + 14, wy - 7, BLUE, 3)
            cv.line(wx + 14, wy - 7, wx + 28, wy, BLUE, 3)
    # lifebuoy
    cv.ring(x + w - 52, y + h - 34, 16, ORANGE, 7)
    cv.rect(x, y + h - 4, w, 4, INK)


# ---------------------------------------------------------------- layout
def rule(cv, y, t=3):
    cv.hline(30, y, 964, INK, t)


def story_block(cv, x, y, w, kicker, headline, deck, scene, icon_h):
    cv.text(x, y, kicker, 2, RED)
    y += 22
    hy = y
    max_chars = w // 24
    for line in wrap(headline, max_chars):
        cv.text(x, hy, line, 4, INK)
        hy += 36
    y = hy + 4
    if scene is not None:
        scene(cv, x, y, w, icon_h)
        y += icon_h + 8
    return cv.para(x, y, deck, 2, (60, 60, 60), w, pitch=16)


def main():
    cv = Canvas(W, H, PAPER)

    # ---- masthead
    cv.text(512, 26, "THE WORLD TODAY", 6, INK, align="center")
    rule(cv, 84, 2)
    cv.rect(30, 94, 964, 46, NAVY)
    cv.text(512, 104, "THURSDAY 3 DECEMBER 2026", 4, PAPER, align="center")
    cv.text(512, 150, "THE DAY'S WORLD NEWS - SIX STORIES THAT MATTERED",
            2, GREY, align="center")
    rule(cv, 172, 3)

    # ---- lead story: Kim and Xi
    cv.text(30, 190, "LEAD STORY  -  CHINA / NORTH KOREA", 2, RED)
    hy = 216
    for line in wrap("KIM AND XI MEET IN BEIJING", 18):
        cv.text(30, hy, line, 5, INK)
        hy += 44
    cv.para(30, 312, "Kim Jong Un makes his first state visit to China "
            "- the first by a North Korean leader since 1982. Xi "
            "pledges unwavering support as the two vow deeper "
            "ties, with no mention of denuclearisation.", 2,
            (60, 60, 60), 560)
    cv.text(30, 412, "21-GUN SALUTE IN BEIJING", 2, RED)
    beijing(cv, 620, 190, 374, 236)
    rule(cv, 446, 2)

    # ---- row 2: Kyiv and Epstein
    y2 = 464
    story_block(cv, 30, y2, 472, "WAR IN EUROPE  -  UKRAINE",
                "KYIV STRUCK AS 24 ARE KILLED",
                "Russian strikes hit Kyiv, damaging the German "
                "embassy and the envoy's home.", kyiv, 96)
    story_block(cv, 522, y2, 472, "UNITED STATES  -  WASHINGTON",
                "EPSTEIN FILES BILL GOES TO TRUMP",
                "The Senate passes it unanimously, a day after "
                "the House votes 419-4.", capitol, 96)
    rule(cv, 700, 2)

    # ---- row 3: UN, Estonia, Mauritania (text columns with a colour
    # bar; headlines stay large so the page still reads at 300 px)
    y3 = 714
    cols = [
        (30, "MIDDLE EAST", NAVY,
         "UN: ISRAEL MAY HAVE COMMITTED WAR CRIMES",
         "A UN inquiry finds reasonable grounds Israel may "
         "have committed war crimes in Lebanon."),
        (350, "EUROPE  -  SECURITY", RED,
         "ESTONIA SHUTS ITS BORDER WITH RUSSIA",
         "Tallinn closes the frontier indefinitely, citing "
         "alleged Russian sabotage and arson plots."),
        (670, "AFRICA  -  MIGRATION", BLUE,
         "50 DIE AS BOAT CAPSIZES OFF MAURITANIA",
         "At least 50 migrants die and dozens go missing "
         "after their boat capsizes off the coast."),
    ]
    for x, kicker, bar, headline, deck in cols:
        cv.text(x, y3, kicker, 2, RED)
        hy = y3 + 22
        for line in wrap(headline, 16):
            cv.text(x, hy, line, 3, INK)
            hy += 25
        cv.rect(x, hy + 4, 304, 8, bar)
        cv.para(x, hy + 22, deck, 2, (60, 60, 60), 304, pitch=16)

    # ---- also today strip
    cv.rect(30, 922, 964, 48, NAVY)
    cv.text(48, 930, "ALSO TODAY: CALIFORNIA STORM FLOODS LOS ANGELES - "
            "10 IN. OF RAIN, 1 MISSING", 2, PAPER)
    cv.text(48, 949, "GUKESH DRAWS GAME 7  -  NASA GROWS STRAWBERRIES IN "
            "SPACE-LIKE CHAMBERS", 2, GOLD)
    cv.text(30, 984, "AS REPORTED ON 3 DECEMBER 2026  -  AP  -  BBC  -  "
            "REUTERS  -  NPR", 2, GREY)

    write_png(cv, out_path())


def out_path():
    d = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(d, exist_ok=True)
    return os.path.join(d, "entry.png")


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw.extend(cv.px[y * cv.w * 3:(y + 1) * cv.w * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes, %dx%d)" % (path, len(png), cv.w, cv.h))


if __name__ == "__main__":
    main()
