#!/usr/bin/env python3
"""make.fun news-image-20261129 entry.

Draws a one-page newspaper front page summing up the world news of
Sunday, 29 November 2026, and writes it to entry.png.

Standard library only, no network, no randomness, no timestamps:
running it twice writes byte-identical output.

Usage (local):
    MAKEFUN_OUTPUT_DIR=out python3 main.py
In the grader the output directory is /output.
"""

import binascii
import os
import struct
import sys
import zlib

WIDTH = 1024
HEIGHT = 1024

PAPER = (246, 241, 230)
INK = (17, 17, 17)
RED = (176, 42, 32)
BLUE = (31, 78, 121)
GOLD = (168, 132, 22)
RULE = (198, 190, 172)
CELL = (251, 247, 238)
GREY = (90, 84, 70)

# ---------------------------------------------------------------------------
# 5x7 bitmap font. Each glyph is 7 rows of 5 bits, written here as strings
# ('#' = ink, '.' = empty) and converted to bit masks below. Uppercase only:
# the front page is set in capitals, newspaper style.
# ---------------------------------------------------------------------------

_FONT_ROWS = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10011", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("11111", "00100", "00100", "00100", "00100", "00100", "11111"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10011", "10101", "11001", "10001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01111", "00000", "00000", "00000"),
    '(': ("00011", "00100", "01000", "01000", "01000", "00100", "00011"),
    ')': ("11000", "00100", "00010", "00010", "00010", "00100", "11000"),
    '/': ("00001", "00001", "00010", "00100", "01000", "10000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    # bullet, drawn as a filled 3x3 block in the middle rows
    '\u2022': ("00000", "00000", "01110", "01110", "01110", "00000", "00000"),
    # em dash: a full-width bar across the middle rows
    '\u2014': ("00000", "00000", "11111", "11111", "00000", "00000", "00000"),
}

FONT = {}
for _ch, _rows in _FONT_ROWS.items():
    _mask = []
    for _row in _rows:
        _bits = 0
        for _i, _c in enumerate(_row):
            if _c == '1':
                _bits |= 1 << (4 - _i)
        _mask.append(_bits)
    FONT[_ch] = _mask


def text_width(text, scale):
    """Pixel width of text at the given scale (6 units per char)."""
    return len(text) * 6 * scale


def wrap_text(text, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    words = text.split(' ')
    lines = []
    current = ''
    for word in words:
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= max_chars:
            current += ' ' + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


class Canvas:
    """An RGB pixel buffer with simple drawing primitives."""

    def __init__(self, width, height, bg):
        self.width = width
        self.height = height
        self.pixels = bytearray(bg * (width * height))

    def _offset(self, x, y):
        return (y * self.width + x) * 3

    def set_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            off = self._offset(x, y)
            self.pixels[off] = color[0]
            self.pixels[off + 1] = color[1]
            self.pixels[off + 2] = color[2]

    def fill_rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)
        for yy in range(y0, y1):
            off = self._offset(x0, yy)
            row = bytes(color) * (x1 - x0)
            self.pixels[off:off + (x1 - x0) * 3] = row

    def rect(self, x, y, w, h, color, thickness=1):
        self.fill_rect(x, y, w, thickness, color)
        self.fill_rect(x, y + h - thickness, w, thickness, color)
        self.fill_rect(x, y, thickness, h, color)
        self.fill_rect(x + w - thickness, y, thickness, h, color)

    def line(self, x0, y0, x1, y1, color, thickness=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            if thickness == 1:
                self.set_pixel(x0, y0, color)
            else:
                half = thickness // 2
                self.fill_rect(x0 - half, y0 - half, thickness, thickness, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - half, cy + dy, 2 * half + 1, 1, color)

    def fill_triangle(self, x0, y0, x1, y1, x2, y2, color):
        # Scanline fill: sort vertices by y, then walk edges.
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = 0.0 if by == ay else (y - ay) / (by - ay)
                xa = ax + (bx - ax) * t1
            else:
                t1 = 0.0 if cy == by else (y - by) / (cy - by)
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            x_start = int(min(xa, xb))
            x_end = int(max(xa, xb))
            self.fill_rect(x_start, y, x_end - x_start + 1, 1, color)

    def draw_char(self, x, y, ch, scale, color):
        glyph = FONT.get(ch)
        if glyph is None:
            glyph = FONT['?']
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    self.fill_rect(x + col * scale, y + row * scale,
                                   scale, scale, color)

    def draw_text(self, x, y, text, scale, color):
        for ch in text:
            self.draw_char(x, y, ch, scale, color)
            x += 6 * scale

    def draw_text_centered(self, cx, y, text, scale, color):
        self.draw_text(cx - text_width(text, scale) // 2, y, text, scale, color)

    def draw_wrapped(self, x, y, text, scale, color, max_chars, line_gap):
        lines = wrap_text(text, max_chars)
        for i, line in enumerate(lines):
            self.draw_text(x, y + i * (7 * scale + line_gap), line, scale, color)
        return len(lines)


def png_bytes(canvas):
    """Encode the canvas as a PNG (truecolour, no interlace). Deterministic."""
    raw = bytearray()
    stride = canvas.width * 3
    for y in range(canvas.height):
        raw.append(0)  # filter: None
        start = y * stride
        raw += canvas.pixels[start:start + stride]
    compressed = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        out = struct.pack('>I', len(data)) + kind + data
        out += struct.pack('>I', binascii.crc32(kind + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', canvas.width, canvas.height, 8, 2, 0, 0, 0)
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', compressed)
            + chunk(b'IEND', b''))


# ---------------------------------------------------------------------------
# Simple flat pictograms, one per story. Each draws inside a square box.
# ---------------------------------------------------------------------------

def icon_ballot(cv, x, y, s):
    # ballot box with a checked paper slip
    cv.fill_rect(x + 8, y + 26, s - 16, s - 34, BLUE)
    cv.fill_rect(x + 8, y + 22, s - 16, 5, INK)
    cv.fill_rect(x + 26, y + 6, 20, 18, PAPER)
    cv.rect(x + 26, y + 6, 20, 18, INK, 2)
    cv.line(x + 30, y + 15, x + 34, y + 20, RED, 3)
    cv.line(x + 34, y + 20, x + 42, y + 9, RED, 3)
    cv.fill_rect(x + 16, y + 40, s - 32, 4, PAPER)
    cv.fill_rect(x + 16, y + 50, s - 32, 4, PAPER)


def icon_tanker(cv, x, y, s):
    # oil tanker on waves
    cv.fill_rect(x + 6, y + 34, s - 12, 18, INK)
    cv.fill_rect(x + 12, y + 22, 12, 12, RED)
    cv.fill_rect(x + 28, y + 22, 12, 12, GOLD)
    cv.fill_rect(x + 44, y + 22, 12, 12, BLUE)
    cv.fill_rect(x + s - 16, y + 26, 10, 8, INK)
    cv.line(x + 4, y + 58, x + s - 4, y + 58, BLUE, 3)
    cv.line(x + 10, y + 66, x + s - 10, y + 66, BLUE, 3)


def icon_flag(cv, x, y, s):
    # white flag on a pole
    cv.fill_rect(x + 14, y + 8, 4, s - 16, INK)
    cv.fill_rect(x + 18, y + 10, s - 30, 26, PAPER)
    cv.rect(x + 18, y + 10, s - 30, 26, INK, 2)
    cv.fill_rect(x + 18, y + 44, s - 30, 3, GOLD)
    cv.fill_rect(x + 18, y + 52, s - 40, 3, GOLD)


def icon_rocket(cv, x, y, s):
    # rocket with stars
    cv.fill_rect(x + 6, y + 12, 4, 4, GOLD)
    cv.fill_rect(x + s - 14, y + 20, 4, 4, GOLD)
    cv.fill_rect(x + 10, y + s - 14, 4, 4, GOLD)
    cv.fill_triangle(x + s // 2 - 9, y + 30, x + s // 2 + 9, y + 30,
                     x + s // 2, y + 8, RED)
    cv.fill_rect(x + s // 2 - 9, y + 30, 18, 22, INK)
    cv.fill_rect(x + s // 2 - 4, y + 36, 8, 8, PAPER)
    cv.fill_triangle(x + s // 2 - 16, y + 44, x + s // 2 - 9, y + 40,
                     x + s // 2 - 9, y + 54, BLUE)
    cv.fill_triangle(x + s // 2 + 16, y + 44, x + s // 2 + 9, y + 40,
                     x + s // 2 + 9, y + 54, BLUE)
    cv.fill_triangle(x + s // 2 - 5, y + 52, x + s // 2 + 5, y + 52,
                     x + s // 2, y + 66, GOLD)


def icon_swiss(cv, x, y, s):
    # Swiss cross
    cv.fill_rect(x + 8, y + 8, s - 16, s - 16, RED)
    cv.fill_rect(x + s // 2 - 5, y + 16, 10, s - 32, PAPER)
    cv.fill_rect(x + 16, y + s // 2 - 5, s - 32, 10, PAPER)


def icon_shield(cv, x, y, s):
    # shield with a check mark
    cv.fill_triangle(x + 10, y + 10, x + s - 10, y + 10,
                     x + s // 2, y + s - 8, BLUE)
    cv.fill_rect(x + 10, y + 10, s - 20, 26, BLUE)
    cv.line(x + 22, y + 34, x + 30, y + 44, PAPER, 4)
    cv.line(x + 30, y + 44, x + 50, y + 20, PAPER, 4)


def icon_drone(cv, x, y, s):
    # quadcopter drone
    cv.fill_rect(x + s // 2 - 7, y + s // 2 - 7, 14, 14, INK)
    for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        cx = x + s // 2 + dx * 24
        cy = y + s // 2 + dy * 24
        cv.line(x + s // 2, y + s // 2, cx, cy, INK, 3)
        cv.fill_circle(cx, cy, 8, RED)


def icon_boat(cv, x, y, s):
    # small boat with sail on waves
    cv.fill_rect(x + s // 2 - 2, y + 10, 4, 30, INK)
    cv.fill_triangle(x + s // 2 + 2, y + 12, x + s // 2 + 2, y + 36,
                     x + s // 2 + 22, y + 36, RED)
    cv.fill_triangle(x + s // 2 - 20, y + 40, x + s // 2 + 20, y + 40,
                     x + s // 2 + 14, y + 52, BLUE)
    cv.fill_triangle(x + s // 2 - 20, y + 40, x + s // 2 - 14, y + 52,
                     x + s // 2 + 14, y + 52, BLUE)
    cv.line(x + 4, y + 60, x + s - 4, y + 60, BLUE, 3)
    cv.line(x + 10, y + 68, x + s - 10, y + 68, BLUE, 3)


def icon_court(cv, x, y, s):
    # courthouse: pediment and columns
    cv.fill_triangle(x + 6, y + 12, x + s - 6, y + 12,
                     x + s // 2, y + 28, INK)
    for i in range(3):
        cx = x + 14 + i * 22
        cv.fill_rect(cx, y + 32, 8, 26, INK)
    cv.fill_rect(x + 8, y + 58, s - 16, 6, INK)


# ---------------------------------------------------------------------------
# The day's stories. Lead story first, then the grid. Headlines and summaries
# are written in capitals (the bitmap font is uppercase only) and kept short
# so they fit the cells at the chosen scales.
# ---------------------------------------------------------------------------

LEAD = {
    'kicker': 'SPAIN \u2022 ELECTION',
    'headline': 'SPAIN SWINGS RIGHT',
    'summary': [
        'PP AND VOX WIN 186 OF 350 SEATS.',
        'SANCHEZ CONCEDES AFTER EIGHT YEARS IN POWER.',
        'FEIJOO SET TO BECOME PRIME MINISTER.',
    ],
    'icon': icon_ballot,
}

GRID = [
    {
        'kicker': 'MIDDLE EAST',
        'headline': 'IRAN SAYS 3 TANKERS HIT MINES',
        'summary': 'TEHRAN CLAIMS THREE TANKERS STRUCK MINES; THE US SAYS IT STOPPED A MINE-LAYING DRONE.',
        'icon': icon_tanker,
    },
    {
        'kicker': 'UKRAINE',
        'headline': 'ZELENSKYY OFFERS FRONTLINE CEASEFIRE',
        'summary': 'KYIV PROPOSES A CEASEFIRE ALONG THE FRONT LINE AS TALKS CONTINUE.',
        'icon': icon_flag,
    },
    {
        'kicker': 'SPACE',
        'headline': "PAKISTAN'S FIRST ASTRONAUT LANDS",
        'summary': 'SHENZHOU-23 RETURNS WITH MUHAMMAD ZEESHAN ALI, THE FIRST PAKISTANI IN ORBIT.',
        'icon': icon_rocket,
    },
    {
        'kicker': 'SWITZERLAND',
        'headline': 'SWISS EASE ARMS EXPORT CURBS',
        'summary': 'VOTERS BACK LOOSENING LIMITS ON WEAPONS EXPORTS IN A REFERENDUM.',
        'icon': icon_swiss,
    },
    {
        'kicker': 'GAZA',
        'headline': 'ISRAEL BACKS GAZA FORCE PLAN',
        'summary': 'ISRAEL SUPPORTS A PILOT DEPLOYMENT OF A GAZA STABILISATION FORCE.',
        'icon': icon_shield,
    },
    {
        'kicker': 'SUDAN',
        'headline': 'DRONE STRIKE KILLS 14 CIVILIANS',
        'summary': 'FOURTEEN CIVILIANS ARE KILLED IN A DRONE ATTACK IN SUDAN.',
        'icon': icon_drone,
    },
    {
        'kicker': 'GREECE',
        'headline': '2,027 MIGRANTS REACH CRETE',
        'summary': 'A RECORD 2,027 MIGRANTS ARRIVE ON CRETE IN A SINGLE DAY.',
        'icon': icon_boat,
    },
    {
        'kicker': 'TECH',
        'headline': 'OPENAI COUNTERSUES APPLE',
        'summary': 'OPENAI ACCUSES APPLE OF ILLEGALLY PRESSURING ITS SUPPLIERS.',
        'icon': icon_court,
    },
]

DATE_LINE = 'SUNDAY, 29 NOVEMBER 2026'
TITLE = 'THE WORLD IN ONE DAY'
SUBTITLE = "THE DAY'S WORLD NEWS \u2014 IN ONE PAGE"
FOOTER = '29 NOVEMBER 2026 \u2022 EVENTS AS REPORTED THAT DAY'


# ---------------------------------------------------------------------------
# Layout: 1024 x 1024 newspaper front page.
#   masthead + date line, one lead story, then a 2 x 4 grid of stories.
# ---------------------------------------------------------------------------

MARGIN = 26


def render():
    cv = Canvas(WIDTH, HEIGHT, PAPER)

    # Masthead
    cv.draw_text_centered(WIDTH // 2, 34, TITLE, 6, INK)
    cv.fill_rect(MARGIN, 96, WIDTH - 2 * MARGIN, 5, RED)
    cv.draw_text_centered(WIDTH // 2, 112, DATE_LINE, 4, RED)
    cv.fill_rect(MARGIN, 150, WIDTH - 2 * MARGIN, 2, RULE)
    cv.draw_text_centered(WIDTH // 2, 160, SUBTITLE, 2, GREY)

    # Lead story
    lead_y = 196
    cv.draw_text(MARGIN, lead_y, LEAD['kicker'], 2, RED)
    cv.draw_text(MARGIN, lead_y + 24, LEAD['headline'], 6, INK)
    y = lead_y + 78
    for line in LEAD['summary']:
        cv.draw_text(MARGIN, y, line, 3, INK)
        y += 7 * 3 + 6
    LEAD['icon'](cv, WIDTH - MARGIN - 132, lead_y + 8, 132)
    cv.fill_rect(MARGIN, 366, WIDTH - 2 * MARGIN, 2, RULE)

    # Grid of stories: 2 columns x 4 rows
    col_w = 474
    col_gap = 24
    row_h = 138
    row_gap = 12
    grid_y0 = 382
    for i, story in enumerate(GRID):
        col = i % 2
        row = i // 2
        x = MARGIN + col * (col_w + col_gap)
        y = grid_y0 + row * (row_h + row_gap)
        cv.fill_rect(x, y, col_w, row_h, CELL)
        cv.rect(x, y, col_w, row_h, RULE, 1)
        # kicker
        cv.draw_text(x + 12, y + 10, story['kicker'], 2, RED)
        # icon, left column of the cell
        story['icon'](cv, x + 12, y + 36, 76)
        # headline, two lines max, to the right of the icon
        tx = x + 100
        head_lines = wrap_text(story['headline'], 20)
        hy = y + 34
        for line in head_lines[:2]:
            cv.draw_text(tx, hy, line, 3, INK)
            hy += 7 * 3 + 4
        # summary, up to three lines
        cv.draw_wrapped(tx, y + 84, story['summary'], 2, INK, 30, 4)

    # Footer
    cv.fill_rect(MARGIN, 984, WIDTH - 2 * MARGIN, 2, RULE)
    cv.draw_text_centered(WIDTH // 2, 994, FOOTER, 2, GREY)

    return png_bytes(cv)


def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR')
    if not out_dir:
        out_dir = '/output' if os.path.isdir('/output') and os.access('/output', os.W_OK) else 'out'
    os.makedirs(out_dir, exist_ok=True)
    data = render()
    path = os.path.join(out_dir, 'entry.png')
    with open(path, 'wb') as f:
        f.write(data)
    import hashlib
    print('wrote %s (%d bytes, %dx%d)' % (path, len(data), WIDTH, HEIGHT))
    print('sha256: %s' % hashlib.sha256(data).hexdigest())
    return 0


if __name__ == '__main__':
    sys.exit(main())
