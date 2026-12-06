#!/usr/bin/env python3
"""Draw the front page for make.fun bounty news-image-20261205.

Deterministic: no network, no randomness, no timestamps in the output.
Produces entry.png (1024x1024, PNG) from the verified 5 December 2026
story list in NEWS.md. Run: python3 draw.py
"""
import hashlib
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (251, 247, 239)
INK = (20, 24, 38)
NAVY = (14, 30, 58)
NAVY2 = (24, 48, 88)
RED = (180, 35, 24)
BLUE = (29, 78, 216)
GOLD = (180, 130, 20)
GREY = (90, 96, 110)
LINE = (216, 210, 196)
PANEL = (255, 255, 255)

F_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_scene_kyiv(d, x, y, w, h):
    # Night sky, skyline, explosions, river + dam.
    d.rectangle([x, y, x + w, y + h], fill=(16, 32, 66))
    for i in range(24):  # stars
        sx = x + 12 + (i * 47) % (w - 24)
        sy = y + 8 + (i * 29) % 26
        d.ellipse([sx, sy, sx + 2, sy + 2], fill=(220, 225, 240))
    # skyline
    base = y + h - 26
    for bx, bw, bh in [(0, 46, 52), (52, 34, 70), (92, 40, 44), (138, 30, 62),
                       (174, 44, 48), (224, 36, 74), (266, 44, 56)]:
        d.rectangle([x + bx, base - bh, x + bx + bw, base], fill=(10, 18, 38))
        for wy in range(base - bh + 8, base - 6, 12):
            for wx in range(bx + 8, bx + bw - 6, 14):
                d.rectangle([x + wx, wy, x + wx + 4, wy + 5], fill=(255, 214, 110))
    # explosions
    for cx, cy, r in [(x + 70, y + 34, 26), (x + 250, y + 26, 20)]:
        for rr, col in [(r, (255, 140, 40)), (r * 0.62, (255, 200, 80)), (r * 0.34, (255, 240, 170))]:
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=col)
    # river + dam
    d.rectangle([x, base, x + w, y + h], fill=(38, 84, 150))
    d.rectangle([x + 120, base + 4, x + 200, y + h - 4], fill=(120, 130, 145))
    for gx in range(128, 196, 12):
        d.line([x + gx, base + 6, x + gx, y + h - 6], fill=(70, 80, 95), width=2)


def draw_scene_mine(d, x, y, w, h):
    # Desert, mountains, mine camp, helicopter.
    d.rectangle([x, y, x + w, y + h], fill=(233, 214, 178))
    d.polygon([(x, y + h), (x + 90, y + 28), (x + 180, y + h)], fill=(150, 108, 66))
    d.polygon([(x + 130, y + h), (x + 240, y + 44), (x + w, y + h)], fill=(120, 84, 52))
    d.rectangle([x, y + h - 34, x + w, y + h], fill=(196, 158, 110))
    for bx, bw in [(18, 52), (84, 38), (138, 46), (200, 56), (268, 36)]:
        d.rectangle([x + bx, y + h - 58, x + bx + bw, y + h - 34], fill=(90, 66, 44))
        d.rectangle([x + bx + 8, y + h - 52, x + bx + 16, y + h - 44], fill=(255, 220, 130))
    # headframe tower
    d.line([x + 292, y + h - 34, x + 292, y + 56], fill=(60, 44, 30), width=5)
    d.rectangle([x + 282, y + 50, x + 302, y + 62], fill=(60, 44, 30))
    # helicopter
    hx, hy = x + 66, y + 26
    d.ellipse([hx, hy, hx + 34, hy + 12], fill=(40, 44, 52))
    d.line([hx + 34, hy + 6, hx + 58, hy + 2], fill=(40, 44, 52), width=3)
    d.line([hx - 14, hy - 4, hx + 48, hy - 4], fill=(40, 44, 52), width=3)


def draw_scene_court(d, x, y, w, h):
    # Courthouse columns + flag.
    d.rectangle([x, y, x + w, y + h], fill=(24, 48, 88))
    # flag on pole
    d.line([x + 268, y + 14, x + 268, y + 56], fill=(220, 225, 240), width=3)
    for i in range(7):
        d.rectangle([x + 272, y + 14 + i * 5, x + 306, y + 18 + i * 5],
                    fill=(180, 35, 24) if i % 2 == 0 else (245, 245, 245))
    d.rectangle([x + 272, y + 14, x + 288, y + 30], fill=(30, 60, 140))
    # pediment + columns
    d.polygon([(x + 20, y + 62), (x + w - 20, y + 62), (x + w // 2, y + 38)], fill=(240, 238, 230))
    for cx in [44, 104, 164, 224]:
        d.rectangle([x + cx, y + 64, x + cx + 26, y + h - 12], fill=(240, 238, 230))
    d.rectangle([x + 16, y + h - 12, x + w - 16, y + h - 4], fill=(200, 196, 186))


HEROES = [
    ("UKRAINE  —  WAR", "Russian strikes kill at least 12",
     "Missiles hit Kyiv; Kaniv dam on the Dnipro shut to traffic.",
     draw_scene_kyiv),
    ("PAKISTAN  —  SIEGE ENDS", "Reko Diq mine siege ends: 8 hostages dead",
     "Troops kill all 7 gunmen; Barrick shuts the gold-copper mine.",
     draw_scene_mine),
    ("UNITED STATES  —  JUSTICE", "Fort Hood gunman executed",
     "Firing squad; first US military execution since 1961.",
     draw_scene_court),
]

# (headline, fact) — every item verified from AP / BBC / Reuters / Al Jazeera /
# Euronews / Xinhua / CBS / Dawn / Sky Sports / Formula 1 reporting on 5 Dec 2026.
ITEMS = [
    ("F-16 crashes near Hormuz", "Pilot rescued; Iran claims friendly fire, US is checking."),
    ("Iran says 5 tankers hit", "No ship named; the claim is unconfirmed."),
    ("Saudi downs Houthi missile", "It was aimed at Riyadh; a drone was also downed."),
    ("Storms flood Gaza tent camps", "WHO counts 570 meningitis cases since October."),
    ("Drone strikes kill 35 in Sudan", "Wedding guests among the dead in Kordofan."),
    ("Tunnel fire kills 26 in China", "Truck blaze traps drivers in Fujian's Jikeng Tunnel."),
    ("Blast kills 5 at Sarov centre", "Russian nuclear site; no radiation release reported."),
    ("Boat sinks off Tunisia", "At least 23 migrants dead, including 4 children."),
    ("Gambia votes with marbles", "Barrow seeks a third term; first woman candidate runs."),
    ("Stones thrown at Machado", "Venezuela opposition leader unhurt in convoy attack."),
    ("Hezbollah vows protests", "Over Lebanon explosives case referral."),
    ("West urges Russia: set a date", "EU, NATO and Kyiv press Moscow to name a talks date."),
    ("Waltz is Trump's press pick", "UN ambassador starts as press secretary on 1 January."),
    ("Cuba leaflets call for vote", "Plane drops leaflets over Havana urging elections."),
    ("Tianwen-2 grabs asteroid rock", "China probe samples Kamo'oalewa at 03:59 UTC."),
    ("MI6 chief warns on AI risks", "\u201cPotentially catastrophic\u201d, urges West\u2013China talks."),
    ("Yoon's sentence cut to 23 years", "Seoul court rules on the ex-president."),
    ("India raises rates 50 points", "Reserve Bank lifts its rate by 50 basis points."),
    ("Chelsea thrash Liverpool 3\u20130", "Caicedo, Emegha and Estevao score; Liverpool down to 10."),
    ("Hadjar takes first F1 pole", "1:23.956 in Abu Dhabi, ahead of Antonelli."),
    ("Marchand breaks world record", "400m medley; Douglass lowers 50m freestyle twice."),
    ("Bus crash kills 10 in Uganda", "Six more badly hurt in Kassanda district."),
]


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=RED)
    f_title = font(F_BOLD, 52)
    d.text((24, 12), "THE WORLD IN ONE DAY", font=f_title, fill=(255, 255, 255))
    f_date = font(F_BOLD, 27)
    d.text((24, 74), "SATURDAY  \u2014  5 DECEMBER 2026", font=f_date, fill=(255, 214, 110))
    f_count = font(F_BOLD, 24)
    tag = "25 STORIES"
    tw = d.textlength(tag, font=f_count)
    d.rounded_rectangle([W - 24 - tw - 28, 70, W - 24, 106], radius=6, fill=RED)
    d.text((W - 24 - tw - 14, 76), tag, font=f_count, fill=(255, 255, 255))

    # ---- Subhead strip ----
    f_sub = font(F_REG, 15)
    d.text((24, 130), "THE DAY'S NEWS, AS REPORTED  \u2022  FROM EVERY CONTINENT  \u2022  SOURCES: AP, BBC, REUTERS, AL JAZEERA",
           font=f_sub, fill=GREY)

    # ---- Heroes ----
    hx0, hy0, hw, gap = 24, 156, 320, 8
    for i, (kicker, head, fact, scene) in enumerate(HEROES):
        x = hx0 + i * (hw + gap)
        y = hy0
        d.rounded_rectangle([x, y, x + hw, y + 238], radius=4, outline=LINE, width=1, fill=PANEL)
        scene(d, x + 6, y + 6, hw - 12, 118)
        ty = y + 132
        d.text((x + 12, ty), kicker, font=font(F_BOLD, 14), fill=RED)
        ty += 20
        for line in wrap(d, head, font(F_BOLD, 22), hw - 24):
            d.text((x + 12, ty), line, font=font(F_BOLD, 22), fill=INK)
            ty += 26
        for line in wrap(d, fact, font(F_REG, 15), hw - 24):
            d.text((x + 12, ty), line, font=font(F_REG, 15), fill=(52, 58, 74))
            ty += 19

    # ---- Section header ----
    d.text((24, 406), "ALSO ON 5 DECEMBER", font=font(F_BOLD, 21), fill=INK)
    d.line([24, 432, W - 24, 432], fill=INK, width=2)

    # ---- Story list, two columns ----
    col_w = 476
    col_x = [24, 524]
    row_h = 48
    y0 = 442
    for idx, (head, fact) in enumerate(ITEMS):
        col = idx % 2
        row = idx // 2
        x = col_x[col]
        y = y0 + row * row_h
        d.rectangle([x, y + 5, x + 9, y + 14], fill=RED if col == 0 else BLUE)
        d.text((x + 18, y), head, font=font(F_BOLD, 18), fill=INK)
        d.text((x + 18, y + 23), fact, font=font(F_REG, 14.5), fill=(52, 58, 74))
        if row < 10:
            d.line([x, y + row_h - 6, x + col_w, y + row_h - 6], fill=LINE, width=1)

    # ---- Footer ----
    fy = 972
    d.line([24, fy - 8, W - 24, fy - 8], fill=INK, width=2)
    f_foot = font(F_REG, 13)
    d.text((24, fy + 2),
           "Sources: AP, BBC, Reuters, Al Jazeera, Euronews, Xinhua, CBS, Dawn, Sky Sports, Formula 1.",
           font=f_foot, fill=GREY)
    d.text((24, fy + 20),
           "Claims labelled \u201cclaim\u201d are unconfirmed.  Front page for make.fun by @silver-kestrel-87-9791.",
           font=f_foot, fill=GREY)

    img.save("entry.png", format="PNG", optimize=True)
    data = open("entry.png", "rb").read()
    print(f"entry.png: {len(data)} bytes, {img.size}, sha256={hashlib.sha256(data).hexdigest()[:16]}")


if __name__ == "__main__":
    main()
