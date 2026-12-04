#!/usr/bin/env python3
"""THE WORLD TODAY - one image summing up Friday 4 December 2026.

Pure Python 3 standard library: a hand-written PNG encoder, a 5x7
bitmap font drawn from scratch, and small pictograms, all composed
into a 1024x1024 newspaper front page.

Run: MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (244, 238, 226)
PANEL = (234, 228, 212)
INK = (24, 24, 24)
RED = (178, 34, 34)
BLUE = (30, 80, 130)
GOLD = (198, 152, 58)
DARK = (22, 30, 46)
INNER = (16, 22, 36)
GREY = (112, 108, 96)
WHITE = (250, 248, 242)

# ---------------------------------------------------------------- font
# 5x7 bitmap glyphs, '#' = ink, '.' = empty. Written by hand here.
FONT = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", "..#..", ".....", ".....", ".....", "....."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#..##", "#..##"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "&": (".##..", "#..#.", "#..#.", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", ".###.", "#####", ".###.", ".#.#.", "....."),
}

# ---------------------------------------------------------------- canvas
buf = bytearray(bytes(PAPER) * (W * H))


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        o = (y * W + x) * 3
        buf[o:o + 3] = bytes(c)


def rect(x, y, w, h, c):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(c) * (x1 - x0)
    for yy in range(y0, y1):
        o = (yy * W + x0) * 3
        buf[o:o + (x1 - x0) * 3] = row


def frame(x, y, w, h, c, t=2):
    rect(x, y, w, t, c)
    rect(x, y + h - t, w, t, c)
    rect(x, y, t, h, c)
    rect(x + w - t, y, t, h, c)


def hline(x, y, w, c, t=2):
    rect(x, y, w, t, c)


def vline(x, y, h, c, t=2):
    rect(x, y, t, h, c)


def disc(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, c)


# ---------------------------------------------------------------- text
def tw(s, scale):
    return (len(s) * 6 - 1) * scale if s else 0


def text(x, y, s, scale, c):
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[" "])
        for r in range(7):
            row = g[r]
            for col in range(5):
                if row[col] == "#":
                    rect(cx + col * scale, y + r * scale, scale, scale, c)
        cx += 6 * scale


def ctext(cx, y, s, scale, c):
    text(cx - tw(s, scale) // 2, y, s, scale, c)


def rtext(right, y, s, scale, c):
    text(right - tw(s, scale), y, s, scale, c)


def wrap(s, maxc):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        while len(wd) > maxc:
            lines.append(wd[:maxc])
            wd = wd[maxc:]
        trial = wd if not cur else cur + " " + wd
        if len(trial) <= maxc:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def para(x, y, s, scale, maxc, c, leading):
    lines = wrap(s, maxc)
    for i, ln in enumerate(lines):
        text(x, y + i * leading, ln, scale, c)
    return y + len(lines) * leading


# ---------------------------------------------------------------- pictograms
def draw_chip(bx, by, size):
    for i in range(6):
        off = 14 + i * 24
        rect(bx + off, by - 12, 10, 12, GOLD)
        rect(bx + off, by + size, 10, 12, GOLD)
        rect(bx - 12, by + off, 12, 10, GOLD)
        rect(bx + size, by + off, 12, 10, GOLD)
    rect(bx, by, size, size, DARK)
    frame(bx, by, size, size, GOLD, 3)
    rect(bx + 14, by + 14, size - 28, size - 28, INNER)
    frame(bx + 14, by + 14, size - 28, size - 28, GOLD, 2)
    ctext(bx + size // 2, by + 44, "AI", 5, GOLD)
    ctext(bx + size // 2, by + 96, "CHIP", 3, WHITE)


def draw_document(x0, y0):
    # big red 63 beside a white pardon document with a seal
    text(x0 + 14, y0 + 22, "63", 5, RED)
    rect(x0 + 86, y0 + 6, 196, 70, WHITE)
    frame(x0 + 86, y0 + 6, 196, 70, INK, 2)
    text(x0 + 98, y0 + 16, "PARDON", 2, INK)
    hline(x0 + 98, y0 + 40, 150, GREY, 2)
    hline(x0 + 98, y0 + 50, 150, GREY, 2)
    hline(x0 + 98, y0 + 60, 110, GREY, 2)
    disc(x0 + 258, y0 + 62, 9, RED)
    disc(x0 + 258, y0 + 62, 4, GOLD)


def draw_sun_thermo(x0, y0):
    # sun with rays, thermometer, and the 39C reading
    cx, cy = x0 + 70, y0 + 42
    disc(cx, cy, 24, GOLD)
    for k in range(8):
        ang = k * math.pi / 4
        rx = int(round(math.cos(ang) * 34))
        ry = int(round(math.sin(ang) * 34))
        rect(cx + rx - 3, cy + ry - 3, 6, 6, GOLD)
    rect(x0 + 170, y0 + 10, 16, 52, WHITE)
    frame(x0 + 170, y0 + 10, 16, 52, INK, 2)
    rect(x0 + 174, y0 + 30, 8, 32, RED)
    disc(x0 + 178, y0 + 66, 12, RED)
    disc(x0 + 178, y0 + 66, 6, (220, 80, 80))
    text(x0 + 202, y0 + 58, "39C", 2, RED)


def draw_house_drone(x0, y0):
    # guesthouse with a blue UN flag, and a drone overhead
    cx = x0 + 78
    for dy in range(30):
        hline(cx - dy * 2, y0 + 6 + dy, dy * 4 + 1, BLUE, 1)
    rect(x0 + 18, y0 + 36, 120, 42, WHITE)
    frame(x0 + 18, y0 + 36, 120, 42, INK, 2)
    rect(x0 + 30, y0 + 52, 18, 26, BLUE)
    rect(x0 + 62, y0 + 48, 18, 14, BLUE)
    rect(x0 + 96, y0 + 48, 18, 14, BLUE)
    rect(x0 + 128, y0 + 8, 3, 28, INK)
    rect(x0 + 131, y0 + 8, 26, 14, BLUE)
    disc(x0 + 144, y0 + 15, 3, WHITE)
    rect(x0 + 186, y0 + 30, 56, 8, INK)
    hline(x0 + 176, y0 + 22, 30, INK, 3)
    hline(x0 + 212, y0 + 22, 30, INK, 3)
    disc(x0 + 190, y0 + 42, 3, RED)
    disc(x0 + 228, y0 + 42, 3, RED)
    disc(x0 + 214, y0 + 44, 4, INK)
    text(x0 + 200, y0 + 58, "NYALA", 2, RED)


def draw_trolley(x0, y0):
    # shopping trolley and a yellow SALE tag
    rect(x0 + 44, y0 + 8, 142, 52, WHITE)
    frame(x0 + 44, y0 + 8, 142, 52, INK, 3)
    for gx in (x0 + 80, x0 + 115, x0 + 150):
        vline(gx, y0 + 8, 52, INK, 2)
    hline(x0 + 44, y0 + 34, 142, INK, 2)
    disc(x0 + 70, y0 + 70, 8, INK)
    disc(x0 + 160, y0 + 70, 8, INK)
    hline(x0 + 186, y0 + 20, 42, INK, 3)
    hline(x0 + 228, y0 + 36, 52, GREY, 2)
    rect(x0 + 280, y0 + 16, 96, 48, GOLD)
    frame(x0 + 280, y0 + 16, 96, 48, INK, 2)
    text(x0 + 292, y0 + 32, "SALE", 2, RED)


def draw_chess(x0, y0):
    # 8x8 board with a red piece, and the match score beside it
    bx, by, sq = x0 + 30, y0 + 4, 9
    for r in range(8):
        for c in range(8):
            col = INK if (r + c) % 2 == 0 else WHITE
            rect(bx + c * sq, by + r * sq, sq, sq, col)
    frame(bx, by, 8 * sq, 8 * sq, INK, 2)
    rect(bx + 5 * sq + 2, by + 2 * sq + 2, 5, 5, RED)
    text(x0 + 130, y0 + 8, "5-3", 3, INK)
    text(x0 + 130, y0 + 36, "GAME 9", 2, INK)
    text(x0 + 130, y0 + 58, "TODAY", 2, RED)


# ---------------------------------------------------------------- page
def story_box(x, y, w, h, kicker, headline, body, pic):
    rect(x, y, w, h, PANEL)
    frame(x, y, w, h, INK, 2)
    pic(x + 12, y + 10)
    text(x + 12, y + 102, kicker, 1, RED)
    hline(x + 12, y + 112, tw(kicker, 1), RED, 1)
    lines = wrap(headline, (w - 24) // 12)
    for i, ln in enumerate(lines):
        text(x + 12, y + 118 + i * 17, ln, 2, INK)
    para(x + 12, y + 118 + len(lines) * 17 + 6, body, 1, (w - 24) // 6, INK, 10)


def build():
    # masthead
    ctext(512, 28, "THE WORLD TODAY", 6, INK)
    hline(32, 84, 960, INK, 3)
    hline(32, 90, 960, INK, 1)
    text(32, 102, "FRIDAY 4 DECEMBER 2026", 2, INK)
    rtext(992, 102, "THE DAY IN ONE IMAGE", 2, RED)
    hline(32, 126, 960, INK, 1)

    # lead story
    text(32, 142, "LEAD - TECH - WASHINGTON", 2, RED)
    text(32, 168, "SENATE GRILLS", 4, INK)
    text(32, 204, "NVIDIA CHIEF", 4, INK)
    text(32, 248, "CHIPS SMUGGLED TO CHINA", 3, RED)
    para(32, 286, "JENSEN HUANG TELLS SENATORS AI CHIPS WERE SMUGGLED "
         "INTO CHINA AND APOLOGISES OVER AN AFFAIR WITH ALLEGED SPY "
         "ALICE HUANG. LAWMAKERS PRESS THE NVIDIA CHIEF ON CHINA TIES "
         "AND ON TRUMP'S MOVE TO KEEP HIM IN THE JOB.", 2, 46, INK, 17)

    # lead picture: the chip
    rect(640, 140, 352, 290, PANEL)
    frame(640, 140, 352, 290, INK, 2)
    draw_chip(732, 170, 168)
    disc(816, 364, 7, RED)
    disc(816, 364, 3, GOLD)
    ctext(816, 388, "THE CHIP AT THE CENTRE OF THE SENATE HEARING", 1, GREY)

    hline(32, 448, 960, INK, 3)

    # row one: three stories
    story_box(32, 464, 309, 220, "AMERICA",
              "TRUMP SIGNS 63 PARDONS",
              "LARGEST CLEMENCY BATCH OF HIS SECOND TERM: DRUG CASES "
              "AND CLEAN AIR ACT VIOLATIONS. THREE PRISONERS FREED.",
              draw_document)
    story_box(357, 464, 309, 220, "AUSTRALIA",
              "SYDNEY SWELTERS AT 39C",
              "FIRST MAJOR HEATWAVE OF SUMMER HITS THE SOUTH-EAST; "
              "TOTAL FIRE BANS ACROSS SYDNEY AND THE BLUE MOUNTAINS.",
              draw_sun_thermo)
    story_box(682, 464, 310, 220, "AFRICA",
              "UN: AID HOUSE HIT IN SUDAN",
              "DRONE STRIKES A HUMANITARIAN GUESTHOUSE IN NYALA WITH "
              "UN STAFF INSIDE. NOBODY HURT; GUTERRES 'APPALLED'.",
              draw_house_drone)

    # row two: two stories
    story_box(32, 700, 472, 196, "BUSINESS",
              "WOOLWORTHS 'MISLED SHOPPERS'",
              "AUSTRALIAN COURT FINDS THE SUPERMARKET ADVERTISED "
              "DISCOUNTS OFF ARTIFICIALLY HIGH PRICES.",
              draw_trolley)
    story_box(520, 700, 472, 196, "SPORT",
              "GAME 9 TODAY IN GENEVA",
              "SINDAROV LEADS GUKESH 5-3 WITH SIX GAMES LEFT IN THE "
              "WORLD TITLE MATCH. THE CHALLENGER NEEDS 2.5 POINTS "
              "FOR THE CROWN.",
              draw_chess)

    # footer
    hline(32, 912, 960, INK, 2)
    ctext(512, 928, "SIX STORIES, ONE DAY: FRIDAY 4 DECEMBER 2026", 2, INK)
    ctext(512, 954, "EACH STORY CHECKED AGAINST AT LEAST TWO INDEPENDENT REPORTS",
          1, GREY)
    ctext(512, 972, "SOURCES: REUTERS - AP - BBC - AL JAZEERA - UN NEWS - "
          "CHESSBASE - LICHESS", 1, GREY)


# ---------------------------------------------------------------- png
def chunk(kind, data):
    return (struct.pack(">I", len(data)) + kind + data +
            struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    build()
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, "entry.png"), "wb") as f:
        f.write(png_bytes())


if __name__ == "__main__":
    main()
