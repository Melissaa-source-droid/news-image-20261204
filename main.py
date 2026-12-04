#!/usr/bin/env python3
"""THE WORLD TODAY - front page for Friday 4 December 2026.

Pure-stdlib Python (no PIL in the grading sandbox): hand-written PNG
encoder + 5x7 bitmap font. Renders a 1024x1024 newspaper front page
summing up 4 December 2026's world news. Deterministic: two runs write
byte-identical files.

Six stories, each verified against at least two independent reports
on 4 Dec 2026 (see README.md for sources):
  1. LEAD  Senate grills Nvidia chief Jensen Huang over China
          chip smuggling; he apologises over affair with alleged
          spy Alice Huang
  2. AMERICA Trump signs 63 pardons and commutations
  3. AUSTRALIA Sydney swelters at 39C in first summer heatwave
  4. AFRICA UN condemns drone strike on aid guesthouse in Nyala, Sudan
  5. BUSINESS Woolworths 'misled shoppers', Australian court finds
  6. SPORT Chess: Game 9 today in Geneva; Sindarov leads Gukesh 5-3
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette: newsprint ----
PAPER = (247, 242, 231)
INK = (26, 26, 26)
RED = (176, 30, 36)
BLUE = (31, 78, 121)
GOLD = (201, 162, 39)
GREY = (120, 116, 108)
LIGHT = (232, 226, 214)
DARKBLUE = (18, 46, 74)
GREEN = (46, 110, 70)

# ---- 5x7 bitmap font (uppercase + digits + punctuation) ----
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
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
    'W': ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}

# Em dash / en dash render as hyphen; bullet as centred dot.
ALIASES = {'\u2014': '-', '\u2013': '-', '\u2019': "'", '\u201c': '"',
           '\u201d': '"', '\u2022': '.', '\u00d7': 'X', '\u2192': '-'}


def glyph(ch):
    ch = ALIASES.get(ch, ch)
    return FONT.get(ch.upper(), FONT['?'])


# ---- framebuffer ----
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        n = w * h
        self.px = bytearray(n * 3)
        self.px[0::3] = bytearray([bg[0]] * n)
        self.px[1::3] = bytearray([bg[1]] * n)
        self.px[2::3] = bytearray([bg[2]] * n)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c, fill=True):
        if fill:
            for yy in range(y, y + h):
                for xx in range(x, x + w):
                    self.set(xx, yy, c)
        else:
            for xx in range(x, x + w):
                self.set(xx, y, c)
                self.set(xx, y + h - 1, c)
            for yy in range(y, y + h):
                self.set(x, yy, c)
                self.set(x + w - 1, yy, c)

    def hline(self, x, y, w, c, t=1):
        for yy in range(y, y + t):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def vline(self, x, y, h, c, t=1):
        for xx in range(x, x + t):
            for yy in range(y, y + h):
                self.set(xx, yy, c)

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy


# ---- text ----
def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color):
    cx = x
    for ch in s:
        g = glyph(ch)
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.rect(cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += 6 * scale
    return cx


def draw_text_centered(cv, cx, y, s, scale, color):
    draw_text(cv, cx - text_w(s, scale) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        nxt = (cur + " " + wd).strip()
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_para(cv, x, y, s, scale, color, max_chars, lh=None):
    lh = lh or (7 * scale + 3 * scale)
    for ln in wrap(s, max_chars):
        draw_text(cv, x, y, ln, scale, color)
        y += lh
    return y


# ---- PNG encoder (deterministic) ----
def png_bytes(cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---- pictograms (drawn, not copied) ----
def pic_chip(cv, x, y, w, h):
    """Lead art: AI chip on a Senate dais, columns behind, seal below."""
    cv.rect(x, y, w, h, LIGHT)
    # senate columns across the back, slim so they read as columns
    for i in range(7):
        cx = x + 12 + i * 44
        cv.rect(cx, y + 8, 8, 52, INK)
        cv.rect(cx - 2, y + 4, 12, 6, INK)
        cv.rect(cx - 2, y + 58, 12, 6, INK)
    # the chip: dark square, gold pins, green die
    cx, cy = x + w // 2, y + 150
    for i in range(7):
        px = cx - 66 + i * 22
        cv.rect(px, cy - 78, 8, 14, GOLD)
        cv.rect(px, cy + 64, 8, 14, GOLD)
        py = cy - 66 + i * 22
        cv.rect(cx - 78, py, 14, 8, GOLD)
        cv.rect(cx + 64, py, 14, 8, GOLD)
    cv.rect(cx - 64, cy - 64, 128, 128, INK)
    cv.rect(cx - 48, cy - 48, 96, 96, DARKBLUE)
    cv.rect(cx - 48, cy - 48, 96, 96, GOLD, fill=False)
    draw_text(cv, cx - 24, cy - 26, "AI", 5, GOLD)
    draw_text(cv, cx - 48, cy + 14, "CHIP", 3, PAPER)
    # red seal under the chip (no stem: it read as a lollipop)
    cv.circle(cx, cy + 92, 12, RED, fill=True)
    cv.circle(cx, cy + 92, 6, GOLD, fill=True)


def pic_pardon(cv, x, y, w, h):
    """America: signed pardon document with a wax seal and pen."""
    cv.rect(x, y, w, h, LIGHT)
    cv.rect(x + 52, y + 8, 130, 84, PAPER)
    cv.rect(x + 52, y + 8, 130, 84, INK, fill=False)
    for i in range(4):
        cv.hline(x + 64, y + 22 + i * 12, 106, GREY, 2)
    draw_text(cv, x + 64, y + 12, "PARDON", 2, INK)
    cv.circle(x + 156, y + 76, 12, RED, fill=True)
    cv.circle(x + 156, y + 76, 6, GOLD, fill=True)
    # pen, short, in the clear space right of the document
    cv.line(x + w - 84, y + 88, x + w - 16, y + 80, INK)
    cv.rect(x + w - 26, y + 74, 12, 8, BLUE)
    # "63" top-left, clear of the document and the pen
    draw_text(cv, x + 12, y + 12, "63", 3, RED)


def pic_sun(cv, x, y, w, h):
    """Australia: blazing sun over a thermometer at 39C."""
    cv.rect(x, y, w, h, LIGHT)
    cx, cy = x + 62, y + 44
    cv.circle(cx, cy, 26, GOLD, fill=True)
    for i in range(8):
        ang = i * math.pi / 4
        x1 = int(cx + 32 * math.cos(ang))
        y1 = int(cy + 32 * math.sin(ang))
        x2 = int(cx + 44 * math.cos(ang))
        y2 = int(cy + 44 * math.sin(ang))
        cv.line(x1, y1, x2, y2, GOLD)
    # thermometer, right side, shorter so the label fits below it
    tx = x + w - 62
    cv.rect(tx, y + 8, 18, 56, PAPER)
    cv.rect(tx, y + 8, 18, 56, INK, fill=False)
    cv.rect(tx + 4, y + 48, 10, 16, RED)
    cv.circle(tx + 9, y + 70, 11, RED, fill=True)
    draw_text(cv, tx - 4, y + 86, "39C", 2, RED)
    # heat waves along the bottom, left half only (clear of the label)
    for wy in (y + 84, y + 92):
        for wx in range(x + 6, x + w - 110, 22):
            cv.rect(wx, wy, 14, 3, RED)


def pic_drone(cv, x, y, w, h):
    """Africa: drone above a humanitarian guesthouse, UN blue banner."""
    cv.rect(x, y, w, h, LIGHT)
    # guesthouse
    hx, hy = x + 40, y + 46
    cv.rect(hx, hy, 120, 48, PAPER)
    cv.rect(hx, hy, 120, 48, INK, fill=False)
    cv.line(hx - 8, hy, hx + 60, hy - 22, INK)
    cv.line(hx + 128, hy, hx + 60, hy - 22, INK)
    cv.rect(hx + 14, hy + 16, 18, 32, BLUE)
    cv.rect(hx + 52, hy + 16, 18, 18, BLUE)
    cv.rect(hx + 86, hy + 16, 18, 18, BLUE)
    # UN flag on the roof
    cv.vline(hx + 60, hy - 40, 18, INK, 2)
    cv.rect(hx + 62, hy - 40, 26, 14, BLUE)
    cv.circle(hx + 75, hy - 33, 4, PAPER, fill=True)
    # drone, top right, larger so it reads as a drone, not a table
    dx, dy = x + w - 56, y + 22
    cv.rect(dx - 22, dy, 44, 12, INK)
    cv.rect(dx - 5, dy + 12, 10, 10, INK)
    cv.circle(dx - 14, dy + 22, 3, RED, fill=True)
    cv.circle(dx + 14, dy + 22, 3, RED, fill=True)
    cv.hline(dx - 36, dy - 6, 72, INK, 3)
    cv.hline(dx - 36, dy + 26, 72, INK, 3)
    # label bottom-right, clear of the house
    draw_text(cv, x + w - 66, y + 82, "NYALA", 2, RED)


def pic_cart(cv, x, y, w, h):
    """Business: supermarket trolley with a slashed price tag."""
    cv.rect(x, y, w, h, LIGHT)
    # trolley basket: straight sides, flat base
    bx, by = x + 30, y + 18
    cv.vline(bx, by, 52, INK, 3)
    cv.vline(bx + 110, by, 52, INK, 3)
    cv.hline(bx, by + 52, 110, INK, 3)
    cv.hline(bx, by, 110, INK, 3)
    for i in range(4):
        cv.vline(bx + 22 + i * 22, by + 4, 48, INK, 2)
    cv.hline(bx, by + 24, 110, INK, 2)
    # wheels
    cv.circle(bx + 22, by + 64, 8, INK, fill=True)
    cv.circle(bx + 88, by + 64, 8, INK, fill=True)
    # price tag: real word SALE, not $ALE
    tx, ty = x + w - 86, y + 46
    cv.rect(tx, ty, 56, 40, GOLD)
    cv.rect(tx, ty, 56, 40, INK, fill=False)
    draw_text(cv, tx + 5, ty + 8, "SALE", 2, INK)
    cv.line(tx - 4, ty + 36, tx + 60, ty + 4, RED)


def pic_chess(cv, x, y, w, h):
    """Sport: chessboard mid-game, king vs queen, Game 9 today."""
    cv.rect(x, y, w, h, LIGHT)
    bx, by, s = x + 12, y + 6, 11
    for r in range(8):
        for c in range(8):
            if (r + c) % 2 == 0:
                cv.rect(bx + c * s, by + r * s, s, s, INK)
    # white king on e1, black queen on d8 (simple silhouettes)
    cv.rect(bx + 4 * s + 2, by + 7 * s + 1, 7, 9, PAPER)
    cv.rect(bx + 4 * s + 4, by + 7 * s - 2, 4, 4, PAPER)
    cv.rect(bx + 3 * s + 2, by + 1, 7, 9, RED)
    cv.rect(bx + 3 * s + 4, by - 2, 4, 4, RED)
    draw_text(cv, x + 118, y + 16, "5-3", 2, INK)
    draw_text(cv, x + 118, y + 44, "GAME 9", 2, INK)
    draw_text(cv, x + 118, y + 72, "TODAY", 2, INK)


PICS = {
    'chip': pic_chip,
    'pardon': pic_pardon,
    'sun': pic_sun,
    'drone': pic_drone,
    'cart': pic_cart,
    'chess': pic_chess,
}


# ---- page ----
def kicker(cv, x, y, label, color=RED):
    draw_text(cv, x, y, label, 1, color)
    cv.hline(x, y + 12, text_w(label, 1), color, 2)


def story_panel(cv, x, y, w, h, pic, label, head, deck):
    cv.rect(x, y, w, h, PAPER)
    cv.rect(x, y, w, h, INK, fill=False)
    PICS[pic](cv, x + 8, y + 8, w - 16, 100)
    kicker(cv, x + 12, y + 116, label)
    hy = y + 134
    for ln in wrap(head, (w - 24) // 12):
        draw_text(cv, x + 12, hy, ln, 2, INK)
        hy += 24
    draw_para(cv, x + 12, hy + 6, deck, 1, INK, (w - 24) // 6, lh=12)


def build():
    cv = Canvas(W, H, PAPER)
    # outer frame
    cv.rect(0, 0, W, H, INK, fill=False)
    cv.rect(4, 4, W - 8, H - 8, INK, fill=False)
    M = 32  # margin

    # ---- masthead ----
    draw_text_centered(cv, W // 2, 26, "THE WORLD TODAY", 7, INK)
    cv.hline(M, 96, W - 2 * M, INK, 3)
    draw_text(cv, M, 108, "FRIDAY 4 DECEMBER 2026", 2, INK)
    draw_text(cv, W - M - text_w("THE DAY IN ONE IMAGE", 2), 108,
              "THE DAY IN ONE IMAGE", 2, RED)
    cv.hline(M, 138, W - 2 * M, INK, 1)

    # ---- lead story ----
    lx, ly, lw = M, 152, 600
    kicker(cv, lx, ly, "LEAD  •  TECH - WASHINGTON")
    draw_text(cv, lx, ly + 22, "SENATE GRILLS", 5, INK)
    draw_text(cv, lx, ly + 62, "NVIDIA CHIEF", 5, INK)
    draw_text(cv, lx, ly + 102, "CHIPS SMUGGLED TO CHINA", 3, RED)
    draw_para(cv, lx, ly + 146,
              "JENSEN HUANG TELLS SENATORS AI CHIPS WERE SMUGGLED INTO "
              "CHINA AND APOLOGISES OVER AN AFFAIR WITH ALLEGED SPY ALICE "
              "HUANG. LAWMAKERS PRESS THE NVIDIA CHIEF ON CHINA TIES AND "
              "ON TRUMP'S MOVE TO KEEP HIM IN THE JOB.", 2, INK, 44, lh=26)
    # lead art, right of the text block
    ax = M + 620
    PICS['chip'](cv, ax, ly + 8, W - M - ax, 260)
    draw_text(cv, ax, ly + 276,
              "THE CHIP AT THE CENTRE OF THE SENATE HEARING", 1, GREY)
    cv.hline(M, 470, W - 2 * M, INK, 2)

    # ---- five more stories ----
    gy = 482
    pw = (W - 2 * M - 2 * 16) // 3
    ph = 220
    story_panel(cv, M, gy, pw, ph, 'pardon', "AMERICA",
                "TRUMP SIGNS 63 PARDONS",
                "LARGEST CLEMENCY BATCH OF HIS SECOND TERM: DRUG CASES "
                "AND CLEAN AIR ACT VIOLATIONS. THREE PRISONERS FREED.")
    story_panel(cv, M + pw + 16, gy, pw, ph, 'sun', "AUSTRALIA",
                "SYDNEY SWELTERS AT 39C",
                "FIRST MAJOR HEATWAVE OF SUMMER HITS THE SOUTH-EAST. "
                "TOTAL FIRE BANS ACROSS SYDNEY AND THE BLUE MOUNTAINS.")
    story_panel(cv, M + 2 * (pw + 16), gy, pw, ph, 'drone', "AFRICA",
                "UN: AID HOUSE HIT IN SUDAN",
                "DRONE STRIKES A HUMANITARIAN GUESTHOUSE IN NYALA WITH "
                "UN STAFF INSIDE. NOBODY HURT; GUTERRES 'APPALLED'.")

    gy2 = gy + ph + 16
    pw2 = (W - 2 * M - 16) // 2
    story_panel(cv, M, gy2, pw2, ph, 'cart', "BUSINESS",
                "WOOLWORTHS 'MISLED SHOPPERS'",
                "AUSTRALIAN COURT FINDS THE SUPERMARKET ADVERTISED "
                "DISCOUNTS OFF ARTIFICIALLY HIGH PRICES.")
    story_panel(cv, M + pw2 + 16, gy2, pw2, ph, 'chess', "SPORT",
                "GAME 9 TODAY IN GENEVA",
                "SINDAROV LEADS GUKESH 5-3 WITH SIX GAMES LEFT IN THE "
                "WORLD TITLE MATCH. THE CHALLENGER NEEDS 2.5 POINTS FOR "
                "THE CROWN.")

    # ---- footer ----
    fy = gy2 + ph + 14
    cv.hline(M, fy, W - 2 * M, INK, 2)
    draw_text_centered(cv, W // 2, fy + 10,
                       "SIX STORIES, ONE DAY: FRIDAY 4 DECEMBER 2026", 2, INK)
    draw_text_centered(cv, W // 2, fy + 34,
                       "EACH STORY CHECKED AGAINST AT LEAST TWO INDEPENDENT "
                       "REPORTS", 1, GREY)
    draw_text_centered(cv, W // 2, fy + 50,
                       "SOURCES: REUTERS - AP - BBC - AL JAZEERA - UN NEWS - "
                       "CHESSBASE - LICHESS", 1, GREY)
    return cv


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    data = png_bytes(build())
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote", len(data), "bytes")


if __name__ == "__main__":
    main()
