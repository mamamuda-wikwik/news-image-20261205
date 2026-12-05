#!/usr/bin/env python3
"""Render the 5 December 2026 world-news front page as entry.png.

Deterministic, local dev tool only (Pillow). Run: python3 render.py
Output: entry.png, 1024x1024 PNG, under 1 MiB.
"""

import math
import textwrap

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 28

PAPER = (246, 241, 227)
INK = (26, 26, 26)
RULE = (26, 26, 26)
RED = (176, 42, 30)
PANEL_BG = (255, 255, 255)
PANEL_LINE = (201, 194, 174)
MUTED = (90, 86, 76)

SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap measured with the real font."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_center(draw, cx, y, text, fnt, fill=INK):
    draw.text((cx - draw.textlength(text, font=fnt) / 2, y), text, font=fnt, fill=fill)


# ---------------------------------------------------------------- pictograms
def pic_jet(d, x, y, s, c):
    """Flat F-16 silhouette, nose pointing up-right."""
    pts = [
        (x + 0.50 * s, y + 0.02 * s), (x + 0.58 * s, y + 0.30 * s),
        (x + 0.86 * s, y + 0.52 * s), (x + 0.98 * s, y + 0.58 * s),
        (x + 0.70 * s, y + 0.62 * s), (x + 0.66 * s, y + 0.80 * s),
        (x + 0.60 * s, y + 0.98 * s), (x + 0.52 * s, y + 0.78 * s),
        (x + 0.44 * s, y + 0.98 * s), (x + 0.38 * s, y + 0.80 * s),
        (x + 0.34 * s, y + 0.62 * s), (x + 0.06 * s, y + 0.58 * s),
        (x + 0.18 * s, y + 0.52 * s), (x + 0.46 * s, y + 0.30 * s),
    ]
    d.polygon(pts, fill=c)
    d.ellipse([x + 0.44 * s, y + 0.24 * s, x + 0.56 * s, y + 0.38 * s], fill=PAPER)


def pic_mine(d, x, y, s, c):
    """Mountain ridge with a pickaxe."""
    d.polygon([(x, y + s), (x + 0.35 * s, y + 0.30 * s),
               (x + 0.55 * s, y + 0.62 * s), (x + 0.72 * s, y + 0.28 * s),
               (x + s, y + s)], fill=c)
    d.line([(x + 0.18 * s, y + 0.18 * s), (x + 0.62 * s, y + 0.62 * s)],
           fill=RED, width=max(3, int(s * 0.06)))
    d.arc([x + 0.05 * s, y + 0.02 * s, x + 0.42 * s, y + 0.30 * s],
          start=200, end=340, fill=RED, width=max(3, int(s * 0.06)))


def pic_blast(d, x, y, s, c):
    """City skyline under a starburst explosion."""
    for i, (bx, bw, bh) in enumerate([(0.02, 0.20, 0.55), (0.26, 0.16, 0.75),
                                      (0.46, 0.22, 0.48), (0.72, 0.24, 0.68)]):
        d.rectangle([x + bx * s, y + (1 - bh) * s, x + (bx + bw) * s, y + s], fill=c)
    cx, cy, r = x + 0.55 * s, y + 0.30 * s, 0.30 * s
    star = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        star.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(star, fill=(214, 116, 32))
    d.ellipse([cx - r * 0.35, cy - r * 0.35, cx + r * 0.35, cy + r * 0.35],
              fill=(242, 196, 90))


def pic_tunnel(d, x, y, s, c):
    """Road tunnel mouth with flames."""
    d.rectangle([x, y + 0.25 * s, x + s, y + s], fill=c)
    d.pieslice([x + 0.08 * s, y + 0.18 * s, x + 0.92 * s, y + 1.25 * s],
               start=180, end=360, fill=(60, 60, 60))
    d.rectangle([x + 0.42 * s, y + 0.72 * s, x + 0.58 * s, y + s], fill=(250, 210, 90))
    for fx, fh, col in [(0.30, 0.42, (214, 116, 32)), (0.55, 0.55, (224, 84, 32)),
                        (0.72, 0.36, (242, 196, 90))]:
        d.polygon([(x + fx * s, y + (1 - fh) * s),
                   (x + (fx + 0.10) * s, y + (1 - fh - 0.12) * s),
                   (x + (fx + 0.18) * s, y + (1 - fh) * s),
                   (x + (fx + 0.09) * s, y + s)], fill=col)


def pic_atom(d, x, y, s, c):
    """Atom: nucleus with three orbits."""
    cx, cy = x + s / 2, y + s / 2
    for ang in (0, 60, 120):
        rad = math.radians(ang)
        pts = []
        for i in range(72):
            t = 2 * math.pi * i / 72
            ex, ey = 0.46 * s * math.cos(t), 0.20 * s * math.sin(t)
            pts.append((cx + ex * math.cos(rad) - ey * math.sin(rad),
                        cy + ex * math.sin(rad) + ey * math.cos(rad)))
        d.line(pts + [pts[0]], fill=c, width=max(3, int(s * 0.05)))
    d.ellipse([cx - 0.10 * s, cy - 0.10 * s, cx + 0.10 * s, cy + 0.10 * s], fill=RED)


def pic_ballot(d, x, y, s, c):
    """Ballot box with a paper going in."""
    d.rectangle([x + 0.10 * s, y + 0.45 * s, x + 0.90 * s, y + 0.95 * s], fill=c)
    d.rectangle([x + 0.32 * s, y + 0.38 * s, x + 0.68 * s, y + 0.45 * s], fill=INK)
    d.polygon([(x + 0.38 * s, y + 0.05 * s), (x + 0.62 * s, y + 0.05 * s),
               (x + 0.58 * s, y + 0.42 * s), (x + 0.42 * s, y + 0.42 * s)],
              fill=(255, 255, 255), outline=INK)
    d.line([(x + 0.44 * s, y + 0.16 * s), (x + 0.56 * s, y + 0.16 * s)], fill=INK,
           width=max(2, int(s * 0.03)))
    d.line([(x + 0.44 * s, y + 0.24 * s), (x + 0.56 * s, y + 0.24 * s)], fill=INK,
           width=max(2, int(s * 0.03)))
    d.text((x + 0.50 * s - 14, y + 0.62 * s), "✓", font=font(SANS_B, int(s * 0.28)),
           fill=(255, 255, 255))

# ------------------------------------------------------------------- content
PANELS = [
    ("HORMUZ", "U.S. F-16 DOWN NEAR HORMUZ",
     "Iran claims it shot the jet down; the pilot was rescued by a U.S. "
     "drone ship off Oman. Two tankers burn off the UAE after attacks "
     "near the strait.", pic_jet, (31, 58, 95)),
    ("PAKISTAN", "MILITANTS HIT REKO DIQ MINE",
     "Five killed and 24–30 taken hostage at the copper-gold mine in "
     "Balochistan, including an Australian.", pic_mine, (46, 107, 94)),
    ("KYIV", "RUSSIAN STRIKES KILL FOUR IN KYIV",
     "A shopping centre is hit in the capital; a fourth victim dies in "
     "Kaniv.", pic_blast, (163, 74, 40)),
    ("CHINA", "TUNNEL TRUCK FIRE KILLS 26",
     "A truck blaze in an expressway tunnel in Fujian province kills "
     "26 people.", pic_tunnel, (96, 96, 96)),
    ("RUSSIA", "BLAST AT NUCLEAR CENTRE KILLS FIVE",
     "An explosion at the Sarov nuclear research facility kills five "
     "people.", pic_atom, (31, 58, 95)),
    ("GAMBIA", "BARROW SEEKS THIRD TERM",
     "President Adama Barrow seeks a third term in office as Gambians "
     "go to the polls.", pic_ballot, (46, 107, 94)),
]

ALSO_TODAY = [
    "U.S. jobs fall 6,000 in November",
    "S&P 500 drops 1.47% on AI worries",
    "UN: this year's El Niño is the strongest on record",
    "John Bolton gets 6 months + $2.25m fine",
    "Floods hit Gaza tent camps; meningitis cases rise",
    "Planet passes 2°C: Nov 2026 +2.05°C (Copernicus)",
]


def draw_panel(d, x, y, w, h, kicker, headline, body, pic, colour):
    d.rectangle([x, y, x + w, y + h], fill=PANEL_BG, outline=PANEL_LINE, width=2)
    icon = 128
    pad = 16
    d.rectangle([x + pad, y + pad, x + pad + icon, y + pad + icon],
                fill=(238, 233, 219))
    pic(d, x + pad + 8, y + pad + 8, icon - 16, colour)
    tx = x + pad + icon + 14
    tw = x + w - pad - tx
    d.text((tx, y + pad + 2), kicker, font=font(SANS_B, 19), fill=RED)
    hf = font(SERIF_B, 25)
    lines = wrap(d, headline, hf, tw)
    ly = y + pad + 30
    for ln in lines[:2]:
        d.text((tx, ly), ln, font=hf, fill=INK)
        ly += 30
    bf = font(SANS, 17)
    blines = wrap(d, body, bf, tw)
    by = ly + 6
    for ln in blines[:4]:
        d.text((tx, by), ln, font=bf, fill=(52, 50, 46))
        by += 22


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # Masthead
    draw_center(d, W // 2, 30, "THE WORLD IN ONE DAY",
                font(SERIF_B, 58))
    d.line([MARGIN, 108, W - MARGIN, 108], fill=RULE, width=3)
    draw_center(d, W // 2, 122, "SATURDAY, 5 DECEMBER 2026",
                font(SANS_B, 26), fill=RED)
    d.line([MARGIN, 162, W - MARGIN, 162], fill=RULE, width=3)

    # Six panels, 2 columns x 3 rows
    gap = 14
    pw = (W - 2 * MARGIN - gap) // 2
    ph = 222
    top = 178
    for i, (kicker, headline, body, pic, colour) in enumerate(PANELS):
        col, row = i % 2, i // 2
        x = MARGIN + col * (pw + gap)
        y = top + row * (ph + gap)
        draw_panel(d, x, y, pw, ph, kicker, headline, body, pic, colour)

    # Footer: ALSO TODAY
    fy = top + 3 * ph + 2 * gap + 12
    d.rectangle([MARGIN, fy, W - MARGIN, H - MARGIN], fill=(26, 26, 26))
    d.text((MARGIN + 16, fy + 12), "ALSO TODAY",
           font=font(SANS_B, 22), fill=(242, 196, 90))
    ff = font(SANS, 16)
    col_w = (W - 2 * MARGIN - 32) // 2
    for i, item in enumerate(ALSO_TODAY):
        col, row = i % 2, i // 2
        ix = MARGIN + 16 + col * col_w
        iy = fy + 46 + row * 22
        d.text((ix, iy), "•  " + item, font=ff, fill=(240, 236, 224))

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
