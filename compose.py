"""Drawing toolkit for The Horizon Herald (written from scratch, 26 Nov 2026).

Pure Python standard library: a small raster canvas, a hand-drawn 6x8
bitmap font, primitive shapes, and a minimal PNG encoder. No third-party
packages, no network, deterministic output.
"""

import struct
import zlib

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 231)   # warm newsprint
INK = (26, 26, 26)        # body text
NAVY = (20, 38, 63)       # masthead band
GOLD = (201, 162, 39)     # masthead rule
RED = (179, 38, 30)       # kickers, alerts
TEAL = (31, 95, 110)      # secondary accent
SKY = (126, 178, 205)     # panel sky
SEA = (43, 90, 128)       # panel sea
DEEPSEA = (28, 62, 92)
GREY = (120, 116, 108)
LIGHT = (232, 226, 213)   # in-brief box
WHITE = (255, 255, 255)
ORANGE = (224, 110, 32)
YELLOW = (240, 196, 64)
DARKHULL = (48, 52, 58)
GREEN = (46, 125, 70)
SMOKE = (96, 96, 96)

# ------------------------------------------------------- 6x8 bitmap font
# Each glyph: 8 rows, each row a 6-bit integer (bit 5 = leftmost pixel).
# Capitals sit on rows 0-6; lowercase x-height rows 2-6; descenders row 7.
FONT = {
    'A': (12, 18, 33, 33, 63, 33, 33, 0),
    'B': (62, 33, 33, 62, 33, 33, 62, 0),
    'C': (30, 33, 32, 32, 32, 33, 30, 0),
    'D': (60, 34, 33, 33, 33, 34, 60, 0),
    'E': (63, 32, 32, 62, 32, 32, 63, 0),
    'F': (63, 32, 32, 62, 32, 32, 32, 0),
    'G': (30, 33, 32, 47, 33, 33, 31, 0),
    'H': (33, 33, 33, 63, 33, 33, 33, 0),
    'I': (30, 12, 12, 12, 12, 12, 30, 0),
    'J': (7, 2, 2, 2, 2, 34, 28, 0),
    'K': (33, 34, 36, 56, 36, 34, 33, 0),
    'L': (32, 32, 32, 32, 32, 32, 63, 0),
    'M': (33, 51, 45, 33, 33, 33, 33, 0),
    'N': (33, 49, 41, 37, 35, 33, 33, 0),
    'O': (30, 33, 33, 33, 33, 33, 30, 0),
    'P': (62, 33, 33, 62, 32, 32, 32, 0),
    'Q': (30, 33, 33, 33, 37, 34, 29, 0),
    'R': (62, 33, 33, 62, 36, 34, 33, 0),
    'S': (31, 32, 32, 30, 1, 1, 62, 0),
    'T': (63, 12, 12, 12, 12, 12, 12, 0),
    'U': (33, 33, 33, 33, 33, 33, 30, 0),
    'V': (33, 33, 33, 33, 33, 18, 12, 0),
    'W': (33, 33, 33, 33, 45, 51, 33, 0),
    'X': (33, 33, 18, 12, 18, 33, 33, 0),
    'Y': (33, 33, 18, 12, 12, 12, 12, 0),
    'Z': (63, 1, 2, 12, 16, 32, 63, 0),
    'a': (0, 0, 30, 1, 31, 33, 31, 0),
    'b': (32, 32, 62, 33, 33, 33, 62, 0),
    'c': (0, 0, 30, 32, 32, 33, 30, 0),
    'd': (1, 1, 31, 33, 33, 33, 31, 0),
    'e': (0, 0, 30, 33, 63, 32, 30, 0),
    'f': (14, 16, 16, 62, 16, 16, 16, 0),
    'g': (0, 0, 31, 33, 33, 31, 1, 30),
    'h': (32, 32, 62, 33, 33, 33, 33, 0),
    'i': (12, 0, 28, 12, 12, 12, 30, 0),
    'j': (2, 0, 6, 2, 2, 2, 34, 28),
    'k': (32, 32, 36, 40, 56, 40, 36, 0),
    'l': (28, 12, 12, 12, 12, 12, 30, 0),
    'm': (0, 0, 54, 45, 45, 45, 45, 0),
    'n': (0, 0, 62, 33, 33, 33, 33, 0),
    'o': (0, 0, 30, 33, 33, 33, 30, 0),
    'p': (0, 0, 62, 33, 33, 62, 32, 32),
    'q': (0, 0, 31, 33, 33, 31, 1, 1),
    'r': (0, 0, 46, 49, 32, 32, 32, 0),
    's': (0, 0, 31, 32, 30, 1, 62, 0),
    't': (8, 8, 28, 8, 8, 8, 6, 0),
    'u': (0, 0, 33, 33, 33, 37, 27, 0),
    'v': (0, 0, 33, 33, 33, 18, 12, 0),
    'w': (0, 0, 33, 33, 45, 45, 18, 0),
    'x': (0, 0, 33, 18, 12, 18, 33, 0),
    'y': (0, 0, 33, 33, 33, 31, 1, 30),
    'z': (0, 0, 63, 2, 12, 16, 63, 0),
    '0': (30, 33, 35, 37, 41, 49, 33, 30),
    '1': (12, 28, 12, 12, 12, 12, 12, 30),
    '2': (30, 33, 1, 6, 12, 16, 32, 63),
    '3': (63, 2, 4, 14, 1, 1, 33, 30),
    '4': (4, 12, 20, 36, 63, 4, 4, 4),
    '5': (63, 32, 62, 1, 1, 1, 33, 30),
    '6': (14, 16, 32, 62, 33, 33, 33, 30),
    '7': (63, 1, 2, 4, 8, 16, 16, 16),
    '8': (30, 33, 33, 30, 33, 33, 33, 30),
    '9': (30, 33, 33, 33, 31, 1, 2, 28),
    ' ': (0, 0, 0, 0, 0, 0, 0, 0),
    '.': (0, 0, 0, 0, 0, 0, 24, 24),
    ',': (0, 0, 0, 0, 0, 24, 8, 16),
    ':': (0, 0, 24, 24, 0, 24, 24, 0),
    ';': (0, 0, 24, 24, 0, 24, 8, 16),
    '!': (12, 12, 12, 12, 12, 0, 12, 0),
    '?': (30, 33, 1, 6, 12, 0, 12, 0),
    '-': (0, 0, 0, 0, 63, 0, 0, 0),
    "'": (12, 12, 8, 0, 0, 0, 0, 0),
    '"': (18, 18, 18, 0, 0, 0, 0, 0),
    '(': (6, 8, 16, 16, 16, 8, 6, 0),
    ')': (24, 4, 2, 2, 2, 4, 24, 0),
    '/': (1, 2, 4, 8, 16, 32, 0, 0),
    '%': (49, 50, 4, 8, 16, 35, 35, 0),
    '$': (12, 18, 28, 18, 12, 16, 30, 0),
    '&': (28, 34, 40, 16, 42, 36, 25, 0),
    '+': (0, 0, 12, 12, 63, 12, 12, 0),
    '=': (0, 0, 0, 63, 0, 63, 0, 0),
    '*': (0, 0, 18, 12, 63, 12, 18, 0),
    '\u2014': (0, 0, 0, 0, 63, 0, 0, 0),   # em dash, drawn as a bar
    '\u2019': (12, 12, 8, 0, 0, 0, 0, 0),  # right single quote
    '\u201c': (18, 18, 18, 0, 0, 0, 0, 0),
    '\u201d': (18, 18, 18, 0, 0, 0, 0, 0),
    '\u2022': (0, 0, 0, 28, 28, 28, 0, 0),  # bullet
}
CHAR_ADV = 7   # pixels per character at scale 1 (6 px glyph + 1 px gap)
LINE_H = 8     # glyph rows at scale 1


def text_width(s, scale):
    return len(s) * CHAR_ADV * scale - scale


class Canvas:
    """An RGB raster with primitive drawing and a minimal PNG encoder."""

    def __init__(self, w, h, bg=PAPER):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0 = max(x, 0)
        y0 = max(y, 0)
        x1 = min(x + w, self.w)
        y1 = min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 1, color)

    def vline(self, x, y, h, color):
        self.rect(x, y, 1, h, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cy + dy, 2 * dx + 1, color)

    def triangle(self, ax, ay, bx, by, cx, cy, color):
        # Scanline fill: sort vertices by y, walk the two edges.
        pts = sorted(((ax, ay), (bx, by), (cx, cy)), key=lambda p: p[1])
        (x0, y0), (x1, y1), (x2, y2) = pts
        if y0 == y2:
            return
        def edge_x(xa, ya, xb, yb, y):
            if yb == ya:
                return xa
            return xa + (xb - xa) * (y - ya) / (yb - ya)
        for y in range(y0, y2 + 1):
            if y < y1:
                xa = edge_x(x0, y0, x1, y1, y)
                xb = edge_x(x0, y0, x2, y2, y)
            else:
                xa = edge_x(x1, y1, x2, y2, y)
                xb = edge_x(x0, y0, x2, y2, y)
            lo, hi = (xa, xb) if xa < xb else (xb, xa)
            self.hline(int(lo), y, int(hi) - int(lo) + 1, color)

    def glyph(self, x, y, ch, scale, color):
        rows = FONT.get(ch)
        if rows is None:
            rows = FONT['?']
        for r in range(8):
            bits = rows[r]
            if not bits:
                continue
            for c in range(6):
                if bits >> (5 - c) & 1:
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, x, y, s, scale, color):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, color)
            cx += CHAR_ADV * scale
        return cx

    def text_center(self, cx, y, s, scale, color):
        w = text_width(s, scale)
        return self.text(cx - w // 2, y, s, scale, color)

    def wrap(self, s, scale, max_w):
        """Greedy word wrap; returns a list of lines that fit max_w."""
        words = s.split(' ')
        lines = []
        cur = ''
        for word in words:
            trial = word if not cur else cur + ' ' + word
            if text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def paragraph(self, x, y, s, scale, color, max_w, leading=None):
        if leading is None:
            leading = LINE_H * scale + 2
        for line in self.wrap(s, scale, max_w):
            self.text(x, y, line, scale, color)
            y += leading
        return y

    def png_bytes(self):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)  # filter: none
            raw += self.px[yy * stride:(yy + 1) * stride]
        def chunk(tag, data):
            return (struct.pack('>I', len(data)) + tag + data +
                    struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff))
        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr) +
                chunk(b'IDAT', zlib.compress(bytes(raw), 9)) +
                chunk(b'IEND', b''))


def flame(cv, x, y, s):
    """A small stylised flame, s = overall height in pixels."""
    w = int(s * 0.62)
    # outer flame
    cv.triangle(x, y + s, x + w // 2, y, x + w, y + s, ORANGE)
    cv.triangle(x + w // 4, y + s, x + w // 2, y + int(s * 0.35),
                x + 3 * w // 4, y + s, YELLOW)
    cv.disc(x + w // 2, y + int(s * 0.72), max(2, w // 5), YELLOW)


def tanker_scene(cv, x, y, w, h):
    """A burning tanker in a strait: sky, sea, hull, containers, flame, smoke."""
    cv.rect(x, y, w, h, SKY)
    cv.disc(x + w - 52, y + 34, 22, YELLOW)          # low sun
    horizon = y + int(h * 0.62)
    cv.rect(x, horizon, w, h - int(h * 0.62), SEA)    # sea
    cv.rect(x, horizon, w, 3, DEEPSEA)
    # distant headland
    cv.triangle(x, horizon, x + 90, horizon - 26, x + 190, horizon, DEEPSEA)
    # tanker hull
    hull_y = horizon + 14
    cv.rect(x + 28, hull_y, w - 90, 26, DARKHULL)
    cv.triangle(x + w - 62, hull_y, x + w - 30, hull_y + 13,
                x + w - 62, hull_y + 26, DARKHULL)
    # containers
    cx = x + 44
    for col in (RED, TEAL, GOLD, GREEN):
        cv.rect(cx, hull_y - 22, 44, 22, col)
        cx += 48
    # funnel with flame
    cv.rect(x + w - 96, hull_y - 30, 18, 30, INK)
    flame(cv, x + w - 104, hull_y - 78, 52)
    # smoke puffs
    for sx, sy, sr in ((x + w - 118, hull_y - 92, 12),
                       (x + w - 132, hull_y - 108, 9),
                       (x + w - 100, hull_y - 112, 8)):
        cv.disc(sx, sy, sr, SMOKE)
    # wake lines
    for wy in (horizon + 46, horizon + 58):
        cv.hline(x + 20, wy, w - 60, WHITE)


def market_chart(cv, x, y, w, h):
    """Rising bars with a green arrow: Thursday's Asian rebound."""
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x, y, w, 2, GOLD)
    base = y + h - 18
    cv.hline(x + 10, base, w - 20, INK)
    bars = [34, 26, 44, 38, 58, 52, 74]  # rising week, Thursday highest
    top = h - 30
    heights = [max(4, int(v * top / 74)) for v in bars]
    bw = (w - 40) // len(bars)
    for i, v in enumerate(heights):
        bx = x + 16 + i * bw
        col = GREEN if i == len(bars) - 1 else TEAL
        cv.rect(bx, base - v, bw - 6, v, col)
    # arrow over the last bar (kept inside the box)
    ax = x + 16 + (len(bars) - 1) * bw + (bw - 6) // 2
    cv.line(ax - 18, base - 12, ax, base - 24, GREEN)
    cv.triangle(ax - 5, base - 27, ax + 5, base - 27, ax, base - 19, GREEN)
    cv.text(x + 10, y + h - 13, '+1.6% NIKKEI  +1.9% KOSPI  +2.0% TAIEX',
            1, INK)


def missile(cv, x, y, s):
    """A small upright missile silhouette, s = body height in pixels."""
    bw = max(8, s // 6)
    cv.triangle(x, y, x + bw // 2, y - s // 3, x + bw, y, GREY)
    cv.rect(x, y, bw, s, DARKHULL)
    cv.rect(x, y + s // 3, bw, 4, RED)
    cv.triangle(x - bw // 2, y + s, x, y + int(s * 0.72),
                x, y + s, RED)
    cv.triangle(x + bw, y + s, x + bw, y + int(s * 0.72),
                x + bw + bw // 2, y + s, RED)
    flame(cv, x - 2, y + s + 4, 26)
