#!/usr/bin/env python3
"""news-image-20261127 — "The World in One Day — Friday 27 November 2026".

Draws a 1024x1024 newspaper-front-page image summing up the world news of
Friday 27 November 2026, using only the Python standard library. No network,
no files read: every pixel is drawn from the data in this file, so two runs
produce byte-identical output.

Output: MAKEFUN_OUTPUT_DIR (when set) -> /output (when it exists) ->
the directory holding this script. The file is always named entry.png.
"""

import hashlib
import os
import struct
import sys
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- palette ---
PAPER = (247, 243, 234)
INK = (18, 24, 38)
NAVY = (16, 36, 62)
NAVY_DK = (10, 24, 44)
GOLD = (198, 148, 44)
GOLD_LT = (226, 183, 92)
RED = (172, 32, 32)
BLUE = (31, 93, 140)
TEAL = (15, 118, 110)
GREEN = (46, 125, 50)
PURPLE = (98, 60, 140)
BROWN = (122, 72, 32)
CARD = (255, 255, 255)
BORDER = (208, 200, 182)
GREY = (92, 92, 88)
WHITE = (255, 255, 255)
FLAG_BLUE = (0, 91, 187)
FLAG_YEL = (255, 213, 0)

# ------------------------------------------------------------- 5x7 font -----
# Each glyph is 7 rows of 5 cells; '#' is ink, '.' is blank. Baseline is
# row 6; capitals use rows 0-6, lower-case x-height rows 2-6.
FONT = {
    'A': (" ### ", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'B': ("#### ", "#   #", "#   #", "#### ", "#   #", "#   #", "#### "),
    'C': (" ####", "#    ", "#    ", "#    ", "#    ", "#    ", " ####"),
    'D': ("#### ", "#   #", "#   #", "#   #", "#   #", "#   #", "#### "),
    'E': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#####"),
    'F': ("#####", "#    ", "#    ", "#### ", "#    ", "#    ", "#    "),
    'G': (" ####", "#    ", "#    ", "# ###", "#   #", "#   #", " ### "),
    'H': ("#   #", "#   #", "#   #", "#####", "#   #", "#   #", "#   #"),
    'I': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "#####"),
    'J': ("  ###", "   # ", "   # ", "   # ", "   # ", "#  # ", " ##  "),
    'K': ("#   #", "#  # ", "# #  ", "##   ", "# #  ", "#  # ", "#   #"),
    'L': ("#    ", "#    ", "#    ", "#    ", "#    ", "#    ", "#####"),
    'M': ("#   #", "## ##", "# # #", "# # #", "#   #", "#   #", "#   #"),
    'N': ("#   #", "##  #", "##  #", "# # #", "#  ##", "#  ##", "#   #"),
    'O': (" ### ", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'P': ("#### ", "#   #", "#   #", "#### ", "#    ", "#    ", "#    "),
    'Q': (" ### ", "#   #", "#   #", "#   #", "# # #", "#  # ", " ## #"),
    'R': ("#### ", "#   #", "#   #", "#### ", "# #  ", "#  # ", "#   #"),
    'S': (" ####", "#    ", "#    ", " ### ", "    #", "    #", "#### "),
    'T': ("#####", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  "),
    'U': ("#   #", "#   #", "#   #", "#   #", "#   #", "#   #", " ### "),
    'V': ("#   #", "#   #", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'W': ("#   #", "#   #", "#   #", "# # #", "# # #", "## ##", "#   #"),
    'X': ("#   #", "#   #", " # # ", "  #  ", " # # ", "#   #", "#   #"),
    'Y': ("#   #", "#   #", " # # ", "  #  ", "  #  ", "  #  ", "  #  "),
    'Z': ("#####", "    #", "   # ", "  #  ", " #   ", "#    ", "#####"),
    'a': ("     ", " ### ", "    #", " ####", "#   #", "#   #", " ### "),
    'b': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#### "),
    'c': ("     ", "     ", " ####", "#    ", "#    ", "#    ", " ####"),
    'd': ("    #", "    #", " ####", "#   #", "#   #", "#   #", " ####"),
    'e': ("     ", "     ", " ### ", "#   #", "#####", "#    ", " ### "),
    'f': ("  ## ", " #   ", " #   ", "#### ", " #   ", " #   ", " #   "),
    'g': ("     ", " ### ", "#   #", "#   #", " ####", "    #", " ### "),
    'h': ("#    ", "#    ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'i': ("     ", "  #  ", "     ", " ##  ", "  #  ", "  #  ", " ### "),
    'j': ("     ", "   # ", "     ", "  ## ", "   # ", "   # ", " ##  "),
    'k': ("#    ", "#    ", "#  # ", "# #  ", "##   ", "# #  ", "#  # "),
    'l': (" ##  ", "  #  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    'm': ("     ", "     ", "## # ", "# # #", "# # #", "# # #", "# # #"),
    'n': ("     ", "     ", "#### ", "#   #", "#   #", "#   #", "#   #"),
    'o': ("     ", "     ", " ### ", "#   #", "#   #", "#   #", " ### "),
    'p': ("     ", "     ", "#### ", "#   #", "#   #", "#### ", "#    "),
    'q': ("     ", "     ", " ####", "#   #", "#   #", " ####", "    #"),
    'r': ("     ", "     ", "# ## ", "##  #", "#    ", "#    ", "#    "),
    's': ("     ", "     ", " ####", "#    ", " ### ", "    #", "#### "),
    't': (" #   ", " #   ", "#### ", " #   ", " #   ", " #   ", "  ## "),
    'u': ("     ", "     ", "#   #", "#   #", "#   #", "#  ##", " ## #"),
    'v': ("     ", "     ", "#   #", "#   #", "#   #", " # # ", "  #  "),
    'w': ("     ", "     ", "#   #", "#   #", "# # #", "# # #", " # # "),
    'x': ("     ", "     ", "#   #", " # # ", "  #  ", " # # ", "#   #"),
    'y': ("     ", "     ", "#   #", "#   #", " ####", "    #", " ### "),
    'z': ("     ", "     ", "#####", "   # ", "  #  ", " #   ", "#####"),
    '0': (" ### ", "#   #", "#  ##", "# # #", "##  #", "#   #", " ### "),
    '1': ("  #  ", " ##  ", "  #  ", "  #  ", "  #  ", "  #  ", " ### "),
    '2': (" ### ", "#   #", "    #", "   # ", "  #  ", " #   ", "#####"),
    '3': ("#### ", "    #", "    #", " ### ", "    #", "    #", "#### "),
    '4': ("   # ", "  ## ", " # # ", "#  # ", "#####", "   # ", "   # "),
    '5': ("#####", "#    ", "#### ", "    #", "    #", "#   #", " ### "),
    '6': (" ### ", "#    ", "#    ", "#### ", "#   #", "#   #", " ### "),
    '7': ("#####", "    #", "   # ", "   # ", "  #  ", "  #  ", "  #  "),
    '8': (" ### ", "#   #", "#   #", " ### ", "#   #", "#   #", " ### "),
    '9': (" ### ", "#   #", "#   #", " ####", "    #", "    #", " ### "),
    ' ': ("     ", "     ", "     ", "     ", "     ", "     ", "     "),
    '.': ("     ", "     ", "     ", "     ", "     ", " ##  ", " ##  "),
    ',': ("     ", "     ", "     ", "     ", " ##  ", " ##  ", " #   "),
    ':': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", "     "),
    ';': ("     ", " ##  ", " ##  ", "     ", " ##  ", " ##  ", " #   "),
    "'": ("  #  ", "  #  ", " #   ", "     ", "     ", "     ", "     "),
    '"': (" # # ", " # # ", "     ", "     ", "     ", "     ", "     "),
    '!': ("  #  ", "  #  ", "  #  ", "  #  ", "  #  ", "     ", "  #  "),
    '?': (" ### ", "#   #", "    #", "   # ", "  #  ", "     ", "  #  "),
    '-': ("     ", "     ", "     ", " ### ", "     ", "     ", "     "),
    '(': ("   # ", "  #  ", " #   ", " #   ", " #   ", "  #  ", "   # "),
    ')': (" #   ", "  #  ", "   # ", "   # ", "   # ", "  #  ", " #   "),
    '/': ("    #", "    #", "   # ", "  #  ", " #   ", "#    ", "#    "),
    '&': (" ### ", "#   #", "# #  ", " #   ", "# # #", "#  # ", " ## #"),
    '%': ("##  #", "## # ", "   # ", "  #  ", " #   ", "# ## ", "#  ##"),
    '+': ("     ", "  #  ", "  #  ", " ### ", "  #  ", "  #  ", "     "),
    '=': ("     ", "     ", " ### ", "     ", " ### ", "     ", "     "),
    '*': ("     ", " # # ", " ### ", "#####", " ### ", " # # ", "     "),
    '#': (" # # ", " # # ", "#####", " # # ", "#####", " # # ", " # # "),
    '@': (" ### ", "#   #", "# ###", "# # #", "# ###", "#    ", " ### "),
    '_': ("     ", "     ", "     ", "     ", "     ", "     ", "#####"),
    '$': ("  #  ", " ####", "# #  ", " ### ", "  # #", "#### ", "  #  "),
    '[': (" ### ", " #   ", " #   ", " #   ", " #   ", " #   ", " ### "),
    ']': (" ### ", "   # ", "   # ", "   # ", "   # ", "   # ", " ### "),
}


def glyph(ch):
    return FONT.get(ch, FONT['?'])


# ------------------------------------------------------------------ canvas --
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def fill_rect(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c):
        if x0 > x1:
            x0, x1 = x1, x0
        self.fill_rect(x0, y, x1 - x0 + 1, 1, c)

    def vline(self, x, y0, y1, c):
        if y0 > y1:
            y0, y1 = y1, y0
        self.fill_rect(x, y0, 1, y1 - y0 + 1, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_circle(self, cx, cy, r, c):
        for dy in range(-r, r + 1):
            dx = int((r * r - dy * dy) ** 0.5)
            self.hline(cx - dx, cx + dx, cy + dy, c)

    def circle(self, cx, cy, r, c):
        import math
        steps = max(24, r * 4)
        prev = None
        for k in range(steps + 1):
            a = 2 * math.pi * k / steps
            p = (cx + int(round(r * math.cos(a))),
                 cy + int(round(r * math.sin(a))))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], c)
            prev = p

    def ellipse(self, cx, cy, rx, ry, c):
        import math
        steps = max(32, (rx + ry) * 2)
        prev = None
        for k in range(steps + 1):
            a = 2 * math.pi * k / steps
            p = (cx + int(round(rx * math.cos(a))),
                 cy + int(round(ry * math.sin(a))))
            if prev is not None:
                self.line(prev[0], prev[1], p[0], p[1], c)
            prev = p

    def fill_poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for k in range(n):
                x0, y0 = pts[k]
                x1, y1 = pts[(k + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    x = x0 + (y - y0) * (x1 - x0) / (y1 - y0)
                    xs.append(x)
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                self.hline(int(round(xs[k])), int(round(xs[k + 1])), y, c)

    # -- text -------------------------------------------------------------
    def text(self, x, y, s, scale, c):
        adv = 5 * scale + 2
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == '#':
                        self.fill_rect(cx + col * scale, y + row * scale,
                                       scale, scale, c)
            cx += adv
        return cx - x - 2 if s else 0

    def text_w(self, s, scale):
        return len(s) * (5 * scale + 2) - 2 if s else 0

    def wrap(self, s, max_w, scale):
        words = s.split(' ')
        lines = []
        cur = ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines


# -------------------------------------------------------------------- png ---
def write_png(cv, path):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack('>I', len(data)) + tag + data
        out += struct.pack('>I', zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    data = b'\x89PNG\r\n\x1a\n'
    data += chunk(b'IHDR', ihdr)
    data += chunk(b'IDAT', comp)
    data += chunk(b'IEND', b'')
    with open(path, 'wb') as f:
        f.write(data)
    return data


# ------------------------------------------------------------------ icons ---
def icon_scales(cv, x, y, c):
    # balance: post, beam, two pans
    cv.vline(x + 15, y + 2, y + 22, c)
    cv.hline(x + 2, x + 28, y + 6, c)
    cv.fill_poly([(x + 2, y + 6), (x + 8, y + 6), (x + 5, y + 14)], c)
    cv.fill_poly([(x + 22, y + 6), (x + 28, y + 6), (x + 25, y + 14)], c)
    cv.hline(x + 10, x + 20, y + 26, c)


def icon_ballot(cv, x, y, c):
    # ballot paper slipping into a box
    cv.rect(x + 10, y + 0, 12, 12, c, 2)
    cv.hline(x + 13, x + 19, y + 4, c)
    cv.hline(x + 13, x + 19, y + 8, c)
    cv.rect(x + 3, y + 12, 24, 16, c, 2)
    cv.hline(x + 11, x + 19, y + 12, c)


def icon_target(cv, x, y, c):
    cv.circle(x + 15, y + 15, 12, c)
    cv.circle(x + 15, y + 15, 6, c)
    cv.fill_circle(x + 15, y + 15, 2, c)


def icon_storm(cv, x, y, c):
    cv.fill_circle(x + 10, y + 12, 7, c)
    cv.fill_circle(x + 18, y + 10, 8, c)
    cv.fill_rect(x + 4, y + 12, 20, 6, c)
    for dx in (6, 14, 22):
        cv.line(x + dx, y + 22, x + dx - 2, y + 28, c)


def icon_court(cv, x, y, c):
    cv.fill_poly([(x + 2, y + 10), (x + 28, y + 10), (x + 15, y + 2)], c)
    for dx in (6, 13, 20):
        cv.vline(x + dx, y + 12, y + 22, c)
    cv.hline(x + 2, x + 28, y + 24, c)


def icon_star(cv, x, y, c):
    cx, cy, r = x + 15, y + 15, 12
    cv.fill_poly([(cx, cy - r), (cx + 4, cy - 4), (cx + r, cy - 4),
                  (cx + 6, cy + 3), (cx + 9, cy + 11), (cx, cy + 6),
                  (cx - 9, cy + 11), (cx - 6, cy + 3), (cx - r, cy - 4),
                  (cx - 4, cy - 4)], c)


def icon_arrows(cv, x, y, c):
    cv.hline(x + 4, x + 24, y + 10, c)
    cv.fill_poly([(x + 24, y + 6), (x + 24, y + 14), (x + 29, y + 10)], c)
    cv.hline(x + 6, x + 26, y + 20, c)
    cv.fill_poly([(x + 6, y + 16), (x + 6, y + 24), (x + 1, y + 20)], c)


def icon_drop(cv, x, y, c):
    cv.fill_circle(x + 15, y + 18, 9, c)
    cv.fill_poly([(x + 15, y + 2), (x + 8, y + 16), (x + 22, y + 16)], c)


def icon_snow(cv, x, y, c):
    cx, cy = x + 15, y + 15
    for dx, dy in ((0, 12), (11, 6), (11, -6), (0, -12), (-11, -6), (-11, 6)):
        cv.line(cx, cy, cx + dx, cy + dy, c)
    cv.circle(cx, cy, 3, c)


ICONS = {
    'scales': icon_scales, 'ballot': icon_ballot, 'target': icon_target,
    'storm': icon_storm, 'court': icon_court, 'star': icon_star,
    'arrows': icon_arrows, 'drop': icon_drop, 'snow': icon_snow,
}

# -------------------------------------------------------------- the stories --
# (kicker, colour, icon, headline, subline) — 9 cards under the hero.
CARDS = [
    ("CANADA", BLUE, 'scales',
     "TOP COURT UPHOLDS QUEBEC LAW",
     "Bill 21 largely stands; one clause struck down."),
    ("SPAIN", RED, 'ballot',
     "SPAIN'S FINAL TV DEBATE",
     "Housing dominates; Sanchez trails in polls."),
    ("TAIWAN", TEAL, 'target',
     "ISLAND VOTES AS JETS CIRCLE",
     "30 Chinese jets circled as campaigns ended."),
    ("USA", BROWN, 'storm',
     "STORM LEAVES 600,000 IN DARK",
     "Thanksgiving storm; outages peaked near 1m."),
    ("KENYA", PURPLE, 'court',
     "CULT LEADER GUILTY",
     "Mackenzie guilty over 123 Shakahola deaths."),
    ("ISRAEL", NAVY, 'star',
     "EISENKOT GAINS SECOND PARTNER",
     "Democrats join bloc; still short of 61 seats."),
    ("TRADE", GREEN, 'arrows',
     "TPP SECRETARIAT TO BE IN JAPAN",
     "Anti-coercion platform; 3 new talks agreed."),
    ("ENERGY", BROWN, 'drop',
     "US URGED OPEC EXITS",
     "Reuters: US urged pair to quit OPEC."),
    ("CLIMATE", TEAL, 'snow',
     "ANTARCTIC ICE AT RECORD LOW",
     "October lows beat 2023; peak third-lowest ever."),
]

BRIEFS = [
    "Trump welcomes Putin to Dec G20",
    "Trump urges Putin to end 'aggression'",
    "Brazil names Trabuco finance minister",
    "NZ: Luxon one seat short of majority",
    "Myanmar defies part of ICJ order",
    "Ukraine downs drone by laser, a first",
    "N. Korea's Kim orders nuclear expansion",
    "Russian strikes kill 5 in Ukraine",
    "Ukraine, Russia swap soldiers' remains",
    "Colombia hostages freed after siege",
    "Migrant boat sinks off Canaries; 10 dead",
    "Japan: censure of Minister Seki fails",
    "Russia passes record defence budget",
    "Banned Nvidia chips on sale in China",
    "US trade deficit widens for 4th month",
    "Pakistan, Saudi, Turkey defence talks",
    "Iran AI video threatens US tech giants",
    "Marquez retires from MotoGP at Valencia",
    "US tech stocks rebound on Black Friday",
    "Mexico protests over DEA tip line",
]


def draw(cv):
    # --- masthead ------------------------------------------------------
    cv.fill_rect(0, 0, W, 92, NAVY)
    cv.fill_rect(0, 92, W, 4, GOLD)
    cv.text(24, 24, "THE WORLD IN ONE DAY", 5, WHITE)
    date = "FRI 27 NOV 2026"
    cv.text(W - 24 - cv.text_w(date, 3), 32, date, 3, GOLD_LT)
    cv.text(24, 66, "SUM UP 27 NOVEMBER'S WORLD NEWS IN ONE IMAGE", 2, GOLD_LT)

    # --- standfirst ----------------------------------------------------
    stand = "Friday 27 November 2026 - the day's world news in one image"
    cv.text((W - cv.text_w(stand, 2)) // 2, 108, stand, 2, INK)

    # --- hero card -----------------------------------------------------
    cv.fill_rect(24, 132, 976, 168, CARD)
    cv.rect(24, 132, 976, 168, BORDER, 2)
    cv.text(44, 146, "TOP STORY - KYIV", 2, RED)
    cv.text(44, 168, "ZELENSKYY: PUTIN", 4, INK)
    cv.text(44, 202, "'CAN'T BE A FRIEND'", 4, INK)
    hero_sub = ("In a BBC interview, Ukraine's leader calls Trump's "
                "'my friend' for Putin 'strange'. He says Patriot "
                "delays are costing lives.")
    y = 240
    for ln in cv.wrap(hero_sub, 596, 2):
        cv.text(44, y, ln, 2, INK)
        y += 18
    # divider + globe
    cv.vline(648, 144, 288, BORDER)
    cv.fill_circle(828, 208, 58, NAVY)
    cv.ellipse(828, 208, 58, 58, GOLD_LT)
    cv.ellipse(828, 208, 26, 58, GOLD_LT)
    cv.ellipse(828, 208, 58, 20, GOLD_LT)
    cv.hline(772, 884, 208, GOLD_LT)
    cv.fill_circle(852, 186, 4, GOLD)
    cv.fill_circle(806, 226, 4, GOLD)
    cv.fill_circle(838, 236, 3, WHITE)
    cap = "KYIV - BBC INTERVIEW"
    cv.text(828 - cv.text_w(cap, 2) // 2, 276, cap, 2, INK)

    # --- nine story cards ----------------------------------------------
    col_w, row_h, gap = 317, 126, 12
    for idx, (kick, col, icon, head, sub) in enumerate(CARDS):
        cx = 24 + (idx % 3) * (col_w + gap)
        cy = 312 + (idx // 3) * (row_h + gap)
        cv.fill_rect(cx, cy, col_w, row_h, CARD)
        cv.rect(cx, cy, col_w, row_h, BORDER, 1)
        cv.fill_rect(cx, cy, col_w, 4, col)
        cv.text(cx + 12, cy + 12, kick, 2, col)
        ICONS[icon](cv, cx + col_w - 46, cy + 8, col)
        hy = cy + 34
        for ln in cv.wrap(head, col_w - 24, 3):
            cv.text(cx + 12, hy, ln, 3, INK)
            hy += 23
        sy = hy + 4
        for ln in cv.wrap(sub, col_w - 24, 2):
            cv.text(cx + 12, sy, ln, 2, GREY)
            sy += 18

    # --- briefs ---------------------------------------------------------
    cv.text(24, 726, "ALSO ON 27 NOVEMBER", 3, NAVY)
    cv.fill_rect(24, 748, 976, 3, GOLD)
    for i, b in enumerate(BRIEFS):
        col = i // 10
        row = i % 10
        bx = 24 + col * 500
        by = 760 + row * 21
        cv.fill_rect(bx, by + 4, 6, 6, GOLD)
        cv.text(bx + 14, by, b, 2, INK)

    # --- footer ---------------------------------------------------------
    cv.fill_rect(24, 978, 976, 2, BORDER)
    f1 = "Sources: BBC, Reuters, AP, Kyodo, Al Jazeera, France 24,"
    f2 = "Straits Times, ABC, Australian Antarctic Program, Copernicus"
    cv.text((W - cv.text_w(f1, 2)) // 2, 986, f1, 2, GREY)
    cv.text((W - cv.text_w(f2, 2)) // 2, 1004, f2, 2, GREY)


def output_dir():
    env = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env:
        return env
    if os.path.isdir("/output"):
        return "/output"
    return os.path.dirname(os.path.abspath(__file__))


def main():
    cv = Canvas(W, H, PAPER)
    draw(cv)
    out = output_dir()
    os.makedirs(out, exist_ok=True)
    path = os.path.join(out, "entry.png")
    data = write_png(cv, path)
    print("wrote %s (%d bytes, sha256 %s)"
          % (path, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
