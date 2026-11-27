"""render.py — draw "The World in One Day" for Friday 27 November 2026.

A deterministic, pure-stdlib (no third-party imports) renderer. It paints a
1024x1024 newspaper front page: masthead, a lead volcano panel for the Mount
Mayon eruption in the Philippines, four story cards (North Korea, Ukraine /
Russia peace talks, the Cairo tanker fire, the Indonesian mine flood) and a
ticker of the rest of the day's news. Running it twice writes byte-identical
PNGs: fixed coordinates, no randomness, no timestamps, zlib level fixed.

Usage:  python3 render.py [output_path]      (default: entry.png)
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 231)
INK = (26, 26, 26)
NAVY = (20, 33, 61)
GOLD = (201, 162, 39)
RED = (179, 38, 30)
WHITE = (255, 253, 246)
CARD = (255, 253, 246)
GREY = (110, 108, 100)
LIGHT_GREY = (238, 240, 242)
ORANGE = (255, 122, 26)
YELLOW = (255, 194, 26)

# ---------------------------------------------------------------- canvas


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def _off(self, x, y):
        return (y * self.w + x) * 3

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            o = self._off(x, y)
            self.px[o] = c[0]
            self.px[o + 1] = c[1]
            self.px[o + 2] = c[2]

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            o = self._off(x0, yy)
            row = bytes(c) * (x1 - x0)
            self.px[o:o + 3 * (x1 - x0)] = row

    def rect_border(self, x, y, w, h, c, t=2):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x, y, w, c, t=1):
        self.fill_rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.fill_rect(x, y, t, h, c)

    def circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.fill_rect(cx - dx, cy + dy, 2 * dx + 1, 1, c)

    def vgrad(self, x, y, w, h, stops):
        """Vertical gradient. stops: list of (pos 0..1, color), sorted."""
        for yy in range(h):
            p = yy / max(1, h - 1)
            for i in range(len(stops) - 1):
                p0, c0 = stops[i]
                p1, c1 = stops[i + 1]
                if p0 <= p <= p1:
                    t = 0.0 if p1 == p0 else (p - p0) / (p1 - p0)
                    col = tuple(int(c0[k] + (c1[k] - c0[k]) * t) for k in range(3))
                    break
            else:
                col = stops[-1][1]
            self.fill_rect(x, y + yy, w, 1, col)

    def polygon(self, pts, c):
        """Scanline fill of a simple polygon (list of (x, y))."""
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y0, y1 = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for yy in range(y0, y1 + 1):
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if y1p == y2p:
                    continue
                if (yy >= min(y1p, y2p)) and (yy < max(y1p, y2p)):
                    x = x1 + (yy - y1p) * (x2 - x1) / (y2p - y1p)
                    xs.append(x)
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(xs[i])
                xb = int(xs[i + 1])
                if xb >= xa:
                    self.fill_rect(xa, yy, xb - xa + 1, 1, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.fill_rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits each (bit 4 = leftmost pixel). Uppercase only.

FONT = {
    "A": (0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "B": (0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E),
    "C": (0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E),
    "D": (0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E),
    "E": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F),
    "F": (0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10),
    "G": (0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F),
    "H": (0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11),
    "I": (0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "J": (0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C),
    "K": (0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11),
    "L": (0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F),
    "M": (0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11),
    "N": (0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11),
    "O": (0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "P": (0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10),
    "Q": (0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D),
    "R": (0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11),
    "S": (0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E),
    "T": (0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04),
    "U": (0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E),
    "V": (0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04),
    "W": (0x11, 0x11, 0x11, 0x15, 0x15, 0x1B, 0x11),
    "X": (0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11),
    "Y": (0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04),
    "Z": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F),
    "0": (0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E),
    "1": (0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E),
    "2": (0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F),
    "3": (0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E),
    "4": (0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02),
    "5": (0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E),
    "6": (0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E),
    "7": (0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08),
    "8": (0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E),
    "9": (0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0x0C, 0x0C),
    ",": (0, 0, 0, 0, 0x0C, 0x04, 0x08),
    ":": (0, 0x0C, 0x0C, 0, 0x0C, 0x0C, 0),
    ";": (0, 0x0C, 0x0C, 0, 0x0C, 0x04, 0x08),
    "'": (0x04, 0x04, 0x08, 0, 0, 0, 0),
    "-": (0, 0, 0, 0x0E, 0, 0, 0),
    "/": (0x01, 0x01, 0x02, 0x04, 0x08, 0x10, 0x10),
    "(": (0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02),
    ")": (0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08),
    "&": (0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D),
    "%": (0x19, 0x19, 0x02, 0x04, 0x08, 0x13, 0x13),
    "+": (0, 0x04, 0x04, 0x0E, 0x04, 0x04, 0),
    "!": (0x04, 0x04, 0x04, 0x04, 0x04, 0, 0x04),
    "?": (0x0E, 0x11, 0x01, 0x02, 0x04, 0, 0x04),
    '"': (0x0A, 0x0A, 0x0A, 0, 0, 0, 0),
    "=": (0, 0, 0x1F, 0, 0x1F, 0, 0),
    "•": (0, 0x04, 0x0E, 0x0E, 0x0E, 0x04, 0),
}

BLANK = (0, 0, 0, 0, 0, 0, 0)


def text_width(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color, align="left"):
    s = s.upper()
    w = text_width(s, scale)
    if align == "center":
        x = x - w // 2
    elif align == "right":
        x = x - w
    cx = x
    for ch in s:
        glyph = FONT.get(ch, BLANK)
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits & (1 << (4 - col)):
                    cv.fill_rect(cx + col * scale, y + row * scale,
                                 scale, scale, color)
        cx += 6 * scale
    return w


def wrap_text(s, max_w, scale):
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ---------------------------------------------------------------- png


def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += _chunk(b"IHDR", ihdr)
    png += _chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    png += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- icons


def icon_rocket(cv, x, y):
    # A missile pointing up, inside a 76x76 box at (x, y).
    cv.polygon([(x + 38, y + 4), (x + 28, y + 24), (x + 48, y + 24)], RED)
    cv.fill_rect(x + 28, y + 24, 20, 26, (200, 205, 212))
    cv.fill_rect(x + 28, y + 24, 8, 26, (160, 166, 176))
    cv.polygon([(x + 28, y + 50), (x + 16, y + 64), (x + 28, y + 58)], RED)
    cv.polygon([(x + 48, y + 50), (x + 60, y + 64), (x + 48, y + 58)], RED)
    cv.polygon([(x + 38, y + 50), (x + 32, y + 70), (x + 44, y + 70)], ORANGE)
    cv.polygon([(x + 38, y + 56), (x + 34, y + 70), (x + 42, y + 70)], YELLOW)


def icon_talks(cv, x, y):
    # Two overlapping speech bubbles.
    cv.fill_rect(x + 8, y + 10, 36, 26, WHITE)
    cv.rect_border(x + 8, y + 10, 36, 26, INK, 2)
    cv.polygon([(x + 14, y + 36), (x + 20, y + 36), (x + 14, y + 44)], INK)
    cv.fill_rect(x + 32, y + 36, 36, 26, (198, 222, 240))
    cv.rect_border(x + 32, y + 36, 36, 26, INK, 2)
    cv.polygon([(x + 56, y + 62), (x + 62, y + 62), (x + 62, y + 70)], INK)
    for dx in (16, 26, 36):
        cv.circle(x + dx, y + 23, 3, INK)
    for dx in (40, 50, 60):
        cv.circle(x + dx, y + 49, 3, INK)


def icon_flame(cv, x, y):
    # A flame: outer red-orange teardrop, inner yellow core.
    cv.polygon([
        (x + 38, y + 4), (x + 50, y + 22), (x + 58, y + 30),
        (x + 60, y + 48), (x + 52, y + 64), (x + 38, y + 70),
        (x + 24, y + 64), (x + 16, y + 48), (x + 20, y + 30),
        (x + 28, y + 20),
    ], ORANGE)
    cv.polygon([
        (x + 38, y + 30), (x + 46, y + 42), (x + 48, y + 52),
        (x + 44, y + 62), (x + 38, y + 66), (x + 30, y + 60),
        (x + 28, y + 50), (x + 32, y + 40),
    ], YELLOW)
    cv.polygon([(x + 38, y + 46), (x + 43, y + 54), (x + 38, y + 62),
                (x + 33, y + 54)], RED)


def icon_waves(cv, x, y):
    # Three stacked wave bands.
    for i, col in enumerate(((43, 108, 176), (99, 164, 214), (30, 78, 140))):
        yy = y + 18 + i * 18
        for k in range(4):
            cv.circle(x + 10 + k * 20, yy, 11, col)
        cv.fill_rect(x + 4, yy, 68, 8, col)


# ---------------------------------------------------------------- scene


def draw_lead(cv, x, y, w, h):
    # Dawn sky over Mount Mayon.
    cv.vgrad(x, y, w, h, [
        (0.00, (58, 66, 96)),
        (0.45, (122, 104, 110)),
        (0.75, (224, 130, 74)),
        (1.00, (96, 74, 66)),
    ])
    # Hazy sun, low on the horizon, right of the cone.
    cv.circle(x + 800, y + 300, 46, (255, 214, 150))
    cv.circle(x + 800, y + 300, 34, (255, 226, 170))
    # Birds.
    for bx, by in ((180, 150), (220, 132), (860, 140)):
        cv.line(x + bx - 8, y + by, x + bx, y + by - 6, INK, 2)
        cv.line(x + bx, y + by - 6, x + bx + 8, y + by, INK, 2)
    # Distant ridge.
    cv.polygon([
        (x, y + 330), (x + 120, y + 300), (x + 260, y + 336),
        (x + 420, y + 308), (x + 620, y + 338), (x + 780, y + 312),
        (x + w, y + 336), (x + w, y + h), (x, y + h),
    ], (74, 70, 92))
    # Mayon cone: two faces.
    apex = (x + w // 2, y + 96)
    base_l = (x + 130, y + h)
    base_r = (x + w - 130, y + h)
    cv.polygon([base_l, apex, (apex[0], y + h)], (90, 74, 66))
    cv.polygon([apex, base_r, (apex[0], y + h)], (58, 48, 44))
    # Crater glow + lava stream down the right face.
    cv.circle(apex[0], apex[1] + 6, 12, ORANGE)
    cv.circle(apex[0], apex[1] + 6, 6, YELLOW)
    cv.polygon([
        (apex[0] + 2, apex[1] + 10), (apex[0] + 16, apex[1] + 10),
        (apex[0] + 44, y + 250), (apex[0] + 30, y + 250),
    ], ORANGE)
    cv.polygon([
        (apex[0] + 30, y + 250), (apex[0] + 44, y + 250),
        (apex[0] + 62, y + 330), (apex[0] + 48, y + 330),
    ], (255, 160, 60))
    # Ash plume: rising, drifting right.
    plume = [
        (512, 88, 26, (141, 133, 125)), (540, 66, 34, (163, 155, 146)),
        (580, 52, 40, (141, 133, 125)), (628, 44, 44, (179, 174, 166)),
        (682, 48, 38, (141, 133, 125)), (726, 62, 30, (163, 155, 146)),
        (760, 82, 22, (141, 133, 125)), (500, 66, 22, (111, 104, 98)),
        (470, 78, 18, (141, 133, 125)), (606, 78, 30, (111, 104, 98)),
        (660, 84, 26, (179, 174, 166)),
    ]
    for px, py, pr, col in plume:
        cv.circle(x + px, y + py, pr, col)
    # Foreground hills + a tiny village.
    cv.polygon([
        (x, y + 380), (x + 180, y + 352), (x + 380, y + 384),
        (x + 620, y + 356), (x + 820, y + 386), (x + w, y + 364),
        (x + w, y + h), (x, y + h),
    ], (46, 74, 47))
    cv.polygon([
        (x, y + 412), (x + 240, y + 388), (x + 520, y + 414),
        (x + 780, y + 390), (x + w, y + 412), (x + w, y + h), (x, y + h),
    ], (36, 59, 38))
    for hx, hy in ((180, 408), (210, 414), (770, 402), (806, 410)):
        cv.fill_rect(x + hx, y + hy, 16, 12, (30, 30, 30))
        cv.fill_rect(x + hx + 4, y + hy + 4, 4, 4, (255, 194, 26))
        cv.fill_rect(x + hx + 10, y + hy + 4, 4, 4, (255, 194, 26))


def draw_card(cv, x, y, w, h, kicker, headline, deck, icon):
    cv.fill_rect(x, y, w, h, CARD)
    cv.rect_border(x, y, w, h, INK, 2)
    cv.fill_rect(x, y, w, 6, RED)
    # Icon box.
    cv.fill_rect(x + 16, y + 16, 76, 76, LIGHT_GREY)
    cv.rect_border(x + 16, y + 16, 76, 76, INK, 2)
    icon(cv, x + 16, y + 16)
    # Kicker + headline beside the icon.
    draw_text(cv, x + 108, y + 20, kicker, 2, RED)
    lines = wrap_text(headline, w - 108 - 16, 3)
    ty = y + 46
    for ln in lines[:2]:
        draw_text(cv, x + 108, ty, ln, 3, INK)
        ty += 24
    # Deck across the full card width.
    dlines = wrap_text(deck, w - 32, 2)
    dy = y + 106
    for ln in dlines[:3]:
        draw_text(cv, x + 16, dy, ln, 2, (58, 58, 58))
        dy += 18
    # Footer rule + dateline.
    cv.hline(x + 16, y + h - 26, w - 32, (200, 196, 186), 2)
    draw_text(cv, x + 16, y + h - 18, "WORLD NEWS - 27 NOV 2026", 2, GREY)


# ---------------------------------------------------------------- compose


def render(out_path):
    cv = Canvas(W, H, PAPER)
    cv.rect_border(6, 6, W - 12, H - 12, INK, 3)

    # Masthead.
    cv.fill_rect(10, 10, W - 20, 102, NAVY)
    draw_text(cv, W // 2, 20, "THE WORLD IN ONE DAY", 7, PAPER, "center")
    cv.hline(212, 76, W - 424, GOLD, 3)
    draw_text(cv, W // 2, 82, "FRIDAY 27 NOVEMBER 2026", 3, GOLD, "center")

    # Lead panel: volcano scene + caption bar.
    draw_lead(cv, 24, 124, 976, 366)
    cv.fill_rect(24, 490, 976, 58, NAVY)
    draw_text(cv, 40, 496, "MAYON ERUPTS", 5, WHITE)
    draw_text(cv, 40, 532, "ASH 3,000 M OVER THE PHILIPPINES, FEARS OF A BIGGER BLAST",
              2, PAPER)

    # Story grid, 2 x 2.
    cards = [
        ("NORTH KOREA", "KIM VOWS MORE NUKES",
         "NORTH KOREA TO EXPAND ITS NUCLEAR ARSENAL AFTER TRUMP OUTREACH",
         icon_rocket),
        ("UKRAINE - RUSSIA", "PEACE TALKS SHIFT",
         "KREMLIN TO BRING EUROPE INTO DECEMBER TALKS; BIGGEST PRISONER "
         "SWAP 'SHORTLY'",
         icon_talks),
        ("EGYPT", "CAIRO FIRE KILLS 31",
         "FUEL TRUCK OVERTURNS ON A CROWDED HIGHWAY IN GIZA, EGYPT",
         icon_flame),
        ("INDONESIA", "MINE FLOOD KILLS 14",
         "14 DEAD, 12 MISSING AFTER FLOODING AT AN INDONESIAN GOLD MINE",
         icon_waves),
    ]
    positions = [(24, 564), (520, 564), (24, 764), (520, 764)]
    for (kx, ky), (kicker, headline, deck, icon) in zip(positions, cards):
        draw_card(cv, kx, ky, 480, 184, kicker, headline, deck, icon)

    # Ticker.
    cv.fill_rect(24, 964, 976, 50, NAVY)
    draw_text(cv, 40, 972,
              "ALSO TODAY: THANKSGIVING STORMS DISRUPT US TRAVEL - TRUMP 17% "
              "INDIA TARIFF", 2, WHITE)
    draw_text(cv, 40, 992,
              "DRAWS PUSHBACK FROM EU AND BRAZIL - GAZA STRIKES - FRENCH "
              "STUDENTS TO MARCH", 2, WHITE)

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    write_png(out_path, cv)
    return out_path


if __name__ == "__main__":
    import sys
    target = sys.argv[1] if len(sys.argv) > 1 else "entry.png"
    render(target)
    print("wrote", target)
