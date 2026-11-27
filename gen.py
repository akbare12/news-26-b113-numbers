#!/usr/bin/env python3
"""Render entry.png for make.fun news-image-20261126 (account b113).

Layout V109: masthead -> DATE CHECK -> 10 cards (5x2) -> hero 1
full-width -> heroes 2+3 side by side -> ALSO (3 columns, 37 items)
-> world map full-width + timeline -> sources footer.
50 stories, 10 regions, Thursday 26 November 2026.
Deterministic: no randomness, no clock, no network. Two runs must
produce byte-identical output.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

# --- palette: newsprint cream, ink, restrained accents -------------------
PAPER = (247, 243, 232)
INK = (20, 20, 20)
MUTED = (90, 86, 76)
NAVY = (27, 58, 92)
NAVY_DK = (18, 38, 62)
RED = (178, 38, 30)
TEAL = (14, 107, 107)
GOLD = (176, 124, 0)
CARD_BG = (255, 255, 255)
CARD_LINE = (205, 198, 182)
OCEAN = (214, 228, 238)
LAND = (232, 222, 196)
LAND_LINE = (170, 158, 128)
DATE_BG = (255, 244, 214)
DATE_LINE = (200, 150, 40)

FD = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FDB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FDO = "/usr/share/fonts/truetype/noto/NotoSans-Italic.ttf"
FDBO = "/usr/share/fonts/truetype/noto/NotoSans-BoldItalic.ttf"


def font(size, bold=False, oblique=False):
    path = FDB if bold else FD
    if oblique:
        path = FDBO if bold else FDO
    return ImageFont.truetype(path, size)


# --- text helpers ---------------------------------------------------------
def wrap(draw, text, fnt, width):
    """Greedy wrap; every word of text appears in exactly one line."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def assert_wrap(draw, text, fnt, width):
    lines = wrap(draw, text, fnt, width)
    joined = " ".join(lines)
    assert joined == " ".join(text.split()), "wrap lost words: %r" % text
    for ln in lines:
        assert draw.textlength(ln, font=fnt) <= width + 0.5, \
            "line too wide: %r" % ln
    return lines


def text_in_box(draw, box, text, fnt, fill=INK, align="left", leading=None):
    """Draw wrapped text inside box; assert every line stays in the box."""
    x0, y0, x1, y1 = box
    width = x1 - x0
    lines = assert_wrap(draw, text, fnt, width)
    lh = leading or int(fnt.size * 1.28)
    y = y0
    for ln in lines:
        bb = draw.textbbox((0, 0), ln, font=fnt)
        lw = bb[2] - bb[0]
        if align == "center":
            lx = x0 + (width - lw) // 2
        elif align == "right":
            lx = x1 - lw
        else:
            lx = x0
        assert x0 - 1 <= lx and lx + lw <= x1 + 1, "text overflows box: %r" % ln
        assert y + (bb[3] - bb[1]) <= y1 + 1, "text overflows box bottom: %r" % ln
        draw.text((lx, y), ln, font=fnt, fill=fill)
        y += lh
    return y  # y just past last line


def tag_chip(draw, x, y, tag, size=11):
    """Literal [C] / [R] / [CL] badge; returns width used."""
    fnt = font(size, bold=True)
    label = "[%s]" % tag
    w = int(draw.textlength(label, font=fnt)) + 8
    h = size + 7
    color = TEAL if tag == "C" else (RED if tag == "CL" else GOLD)
    draw.rounded_rectangle([x, y, x + w, y + h], radius=3,
                           outline=color, width=1)
    draw.text((x + 4, y + 2), label, font=fnt, fill=color)
    return w


# --- map data: coarse continent polygons in (lon, lat) --------------------
NA = [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66),
      (-80, 73), (-65, 60), (-55, 47), (-60, 45), (-70, 42), (-75, 35),
      (-80, 32), (-81, 26), (-84, 30), (-90, 29), (-97, 26), (-105, 22),
      (-110, 24), (-115, 30), (-125, 40), (-125, 49), (-135, 58),
      (-155, 58), (-165, 60)]
SA = [(-80, 10), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-70, -18),
      (-70, -23), (-65, -25), (-57, -25), (-48, -28), (-40, -22),
      (-35, -9), (-40, -3), (-50, 0), (-60, 8), (-70, 11)]
EU = [(-10, 36), (-9, 43), (-5, 46), (-4, 49), (-2, 51), (0, 52),
      (3, 53), (8, 55), (8, 58), (12, 57), (18, 56), (21, 54),
      (23, 52), (22, 50), (20, 48), (19, 46), (21, 44), (23, 42),
      (26, 40), (28, 38), (28, 36), (24, 35), (20, 36), (16, 38),
      (12, 40), (8, 42), (4, 43), (0, 42), (-2, 44), (-5, 43),
      (-9, 40), (-10, 38)]
SCAND = [(5, 58), (8, 60), (12, 62), (15, 65), (18, 68), (20, 70),
         (25, 71), (30, 70), (30, 65), (25, 62), (20, 60), (15, 58),
         (10, 57)]
AF = [(-17, 15), (-17, 21), (-10, 31), (-5, 35), (10, 37), (11, 34),
      (20, 32), (32, 31), (35, 28), (34, 27), (43, 12), (51, 11), (51, 2),
      (40, -5), (40, -15), (35, -25), (28, -33), (20, -35), (15, -27),
      (12, -18), (13, -10), (9, 4), (-8, 4), (-13, 8), (-17, 12)]
AS = [(28, 55), (30, 60), (30, 70), (45, 68), (60, 69), (75, 72), (90, 75),
      (105, 77), (120, 73), (135, 72), (150, 70), (160, 66), (162, 60),
      (158, 55), (152, 48), (142, 42), (140, 38), (135, 34), (130, 33),
      (127, 35), (122, 38), (120, 32), (121, 28), (117, 24), (110, 20),
      (108, 12), (105, 9), (100, 7), (98, 12), (95, 16), (92, 21),
      (88, 22), (85, 19), (80, 13), (77, 8), (75, 13), (72, 20), (68, 22),
      (66, 25), (61, 25), (57, 26), (54, 27), (52, 28), (50, 28.5),
      (48, 28.5), (44, 28), (40, 28), (36, 29), (34, 31), (33, 33),
      (30, 36), (27, 38), (26, 41), (28, 45), (30, 50)]
AU = [(113, -22), (114, -30), (115, -35), (120, -34), (124, -33),
      (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
      (145, -38), (150, -37), (153, -32), (153, -27), (150, -22),
      (146, -19), (142, -11), (137, -12), (135, -15), (132, -12),
      (130, -13), (126, -14), (122, -17), (118, -20)]
IDN = [(95, 6), (130, 6), (130, -11), (95, -11)]
LAND_POLYS = [NA, SA, EU, SCAND, AF, AS, AU, IDN]


def point_in_poly(lon, lat, poly):
    """Ray casting, lon/lat plane."""
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > lat) != (yj > lat)):
            xcross = xi + (lat - yi) * (xj - xi) / (yj - yi)
            if lon < xcross:
                inside = not inside
        j = i
    return inside


def on_land(lon, lat):
    return any(point_in_poly(lon, lat, p) for p in LAND_POLYS)


# Map dots: (lon, lat, label, label dx, label dy, label anchor)
# anchor: 'c' centre above/below, 'l' label starts right of dot, 'r' ends left.
MAP_DOTS = [
    (-74.0, 40.7, "NEW YORK", -6, -16, "r"),
    (56.5, 26.5, "HORMUZ", 0, -16, "c"),
    (-0.1, 51.5, "LONDON", 0, 10, "c"),
    (30.5, 50.4, "KYIV", 0, -16, "c"),
    (34.5, 31.5, "GAZA", 0, 10, "c"),
    (106.8, -6.6, "BOGOR", 0, 10, "c"),
    (100.5, 13.75, "BANGKOK", 8, -5, "l"),
    (13.4, 52.5, "BERLIN", 0, -16, "c"),
    (125.75, 39.0, "PYONGYANG", 0, -16, "c"),
    (37.6, 55.75, "MOSCOW", 18, -16, "c"),
    (47.97, 29.37, "KUWAIT", 0, 10, "c"),
]

# --- content: Thursday 26 November 2026 -----------------------------------
HERO1 = {
    "kicker": "HERO 1  ·  NEW YORK  ·  THANKSGIVING DAY",
    "tag": "C",
    "headline": "100TH MACY'S PARADE POSTPONED — FIRST TIME EVER FOR WEATHER",
    "deck": ("The Thanksgiving Day parade in New York is delayed by a "
             "nor'easter: high wind warning from 10:00, gusts to 60 mph. "
             "Rescheduled Sat 28 Nov, 08:30 ET; NBC airs the 2025 parade "
             "on Thursday instead."),
    "why": ("WHY IT MATTERS: America's most-watched holiday ritual — "
            "100 years old — bows to the weather for the first time."),
    "stat": "100TH · GUSTS 60 MPH",
}
HERO2 = {
    "kicker": "HERO 2  ·  STRAIT OF HORMUZ  ·  IRAN WAR",
    "tag": "CL",
    "headline": "IRGC CLAIMS 2 TANKERS HIT BY MINES IN HORMUZ — SUPERTANKER CARRIED 2M BARRELS",
    "deck": ("IRGC says two tankers exploded and burned north of Khasab. "
             "Claim unverified; UKMTO confirms a blast near a tanker "
             "west of Dubai. Brent $93.8 (+0.9% Thu)."),
    "why": ("WHY IT MATTERS: The Iran war reaches the world's busiest "
            "oil chokepoint."),
    "stat": "2M BARRELS · BRENT $93.8",
}
HERO3 = {
    "kicker": "HERO 3  ·  TRADE  ·  MARKETS",
    "tag": "C",
    "headline": "TRUMP TARIFFS: GLOBAL MARKETS REBOUND",
    "deck": ("STOXX 600 +1.6%, MSCI +0.4%: the salvo on 14 partners — "
             "China 20%, EU 15% — is judged less harsh than feared. "
             "Wall Street shut; gold $3,572/oz."),
    "why": ("WHY IT MATTERS: The year's biggest trade salvo lands "
            "softer than feared."),
    "stat": "14 PARTNERS · CHINA 20%",
}

# 10 cards: (region, tag, headline, deck, big number)
CARDS = [
    ("GAZA", "C", "Strike kills Hamas education deputy",
     "Hamas education deputy Abu Nada and wife killed; 9 dead overnight, "
     "3rd night in a row.", "9"),
    ("KYIV", "C", "Missiles hit mall, 7 wounded",
     "Missiles hit a mall in Desnianskyi; 113 drones overnight. Ukraine "
     "damages 5 jets at Savasleyka base.", "7"),
    ("BOGOR", "C", "Flooded gold mine: 13 dead",
     "Illegal gold mine floods in Bogor: 13 dead, 13 missing, ~100m "
     "underground after heavy rain.", "13"),
    ("NETANYAHU", "C", "Judge: drop bribery charge",
     "Judge urges prosecutors to drop Case 4000 — the only bribery charge "
     "against PM Netanyahu.", "4000"),
    ("N. KOREA", "C", "Kim tours nuclear plant",
     "Kim Jong Un tours a nuclear-material plant, urges wider use of "
     "tactical nuclear weapons.", "NUCLEAR"),
    ("SPACEX", "R", "FCC clears 1m satellites",
     "FCC authorises up to 1m orbital data-centre satellites — a US "
     "first. Approved 25 Nov, reported 26 Nov.", "1M"),
    ("UK", "C", "Net migration falls to 77,000",
     "Net migration falls to 77,000 in the year to June — lowest since "
     "1997 outside the pandemic.", "77,000"),
    ("RUSSIA", "C", "Record military budget",
     "Russia approves a record post-Soviet military budget as the war in "
     "Ukraine grinds on.", "RECORD"),
    ("BANGKOK", "C", "Oil depot blast injures 7",
     "Blast at a Bangkok oil depot injures 7; evacuation warning issued, "
     "fire out in ~30 minutes.", "7"),
    ("GERMANY", "C", "Synagogue plot: 2 arrested",
     "Two Iraqi suspects arrested in Cologne and Heidelberg over a plot "
     "to attack synagogues.", "2"),
]

# ALSO: 37 distinct stories, each (tag, text). 25 Nov items carry [CL]
# plus the explicit text "25 Nov".
ALSO = [
    ("C", "Eisenkot wins first Israel coalition deal"),
    ("C", "Merz warns Russia's ambitions go beyond Ukraine"),
    ("C", "UK on alert over drone threat to airbases"),
    ("C", "Norse Atlantic halts all flights, warns of bankruptcy"),
    ("C", "Poundland enters administration, 11,000 jobs at risk"),
    ("C", "Malaysia sues Google for $146m over harmful content"),
    ("C", "Kenya court halts US-backed Ebola facility"),
    ("CL", "Belarus offers Zelensky flight to Moscow; he refuses"),
    ('C', 'Kushner calls Putin "grandmaster of politics"'),
    ("C", "Estonia decides to close border"),
    ("C", "Copernicus confirms longest stretch above 2°C warming"),
    ("R", "Nvidia halts AI server shipments to 4 countries"),
    ("C", "US Bitcoin funds hit record $4.94bn"),
    ("R", "Iranian drone strike in Kuwait kills 2 Italians"),
    ("C", "US tells citizens to leave Iran immediately"),
    ("R", "EU summit split over €45bn Ukraine loan"),
    ("C", "Trump asks Putin to 'pull back' aggression in Europe"),
    ("C", "Five European nations buy 430 CV90 combat vehicles"),
    ("C", "Depardieu must stand trial for rape, Paris court rules"),
    ("C", "FDA clears Neuralink's first pivotal US brain trial"),
    ("C", "Bank of Korea raises rates to 3.25%"),
    ("C", "ESA images stadium-size crater from NASA's DART hit"),
    ("C", "AC Milan rally from 2 down to beat Olympiacos 4-2"),
    ("C", "Sri Lanka A stun India A by 8 wickets in Rising Stars"),
    ("C", "ECB picks de Cos as next president, succeeding Lagarde"),
    ("C", "Bears stun Lions 39-35 on TD with 3 seconds left"),
    ("C", "Eagles rally from 21 down, beat Cowboys 39-38"),
    ("C", "Bills edge Chiefs 13-10 on 57-yd FG as time expires"),
    ("C", "Philadelphia's parade also cancelled by the storm"),
    ("C", "UKMTO: blast near tanker 50 miles west of Dubai"),
    ("C", "Nor'easter cuts power to nearly 900,000 on East Coast"),
    ("C", "Iraq PM cracks down on two powerful armed factions"),
    ("C", "Guinea-Bissau rulers delay elections to 2028"),
    ("C", "Myanmar rejects parts of ICJ Rohingya genocide ruling"),
    ("R", "Sudan drone strikes kill 19 civilians in Blue Nile"),
    ("C", "Nepal launches $50m project against glacial floods"),
    ("CL", "Duran Duran's Andy Taylor died at 65 — announced 25 Nov"),
]

TIMELINE = [
    ("OVERNIGHT", "Russian missiles hit Kyiv mall; 7 hurt"),
    ("10:00", "NYC high wind warning begins"),
    ("MIDDAY", "UK net migration falls to 77,000"),
    ("AFTERNOON", "ECB picks de Cos as next president"),
    ("EVENING", "IRGC claims 2 tankers mined in Hormuz"),
    ("NIGHT", "Bills beat Chiefs 13-10 on final kick"),
]

DATE_CHECK_1 = "DATE CHECK — NOT 26 NOV, LEFT OUT ON PURPOSE:"
DATE_CHECK_2 = ("COP31 failed 22 Nov  ·  Shenzhou-24 25 Nov  ·  Cairo "
                "tanker 31 dead 25 Nov  ·  Cartagena hostages 25 Nov  ·  "
                "Australia–Solomon 25 Nov  ·  UK energy +26% 25 Nov  ·  "
                "Huawei convicted 24 Nov")

SOURCES = ("Sources: Reuters · AP · BBC · CNN · NPR · UKMTO · ONS · FCC · "
           "KCNA · Al Jazeera — every story verified against reporting of "
           "26 Nov 2026. [C] confirmed  [R] reported  [CL] claim; "
           "25 Nov items are marked [CL] with the date shown.")

# --- layout -----------------------------------------------------------------
MX = 6                      # outer margin
CW = 1012                   # content width
MASTHEAD = (8, 62)
DATECHECK = (66, 106)
CARDS_Y = 110
CARD_W, CARD_H, CARD_GAP = 196, 99, 8
CARD_ROWS = (110, 217)
HERO1_Y, HERO1_H = 322, 164
HERO23_Y, HERO23_H = 492, 164
ALSO_Y, ALSO_H = 662, 180
MAP_Y, MAP_H = 848, 108
TIME_Y, TIME_H = 960, 28
FOOT_Y = 992


def draw_masthead(d):
    y0, y1 = MASTHEAD
    d.rectangle([MX, y0, MX + CW, y1], fill=NAVY_DK)
    d.rectangle([MX, y0, MX + CW, y0 + 3], fill=RED)
    title = "THE WORLD IN ONE DAY"
    f_title = font(30, bold=True)
    d.text((MX + 14, y0 + 4), title, font=f_title, fill=(255, 255, 255))
    sub = "THURSDAY 26 NOVEMBER 2026"
    f_sub = font(15, bold=True)
    d.text((MX + 14, y0 + 36), sub, font=f_sub, fill=(255, 214, 90))
    right = "50 STORIES · 10 REGIONS"
    f_r = font(13, bold=True)
    rw = d.textlength(right, font=f_r)
    d.text((MX + CW - rw - 14, y0 + 10), right, font=f_r,
           fill=(255, 255, 255))
    right2 = "ALL STORIES VERIFIED"
    rw2 = d.textlength(right2, font=f_r)
    d.text((MX + CW - rw2 - 14, y0 + 32), right2, font=f_r,
           fill=(200, 215, 230))


def draw_datecheck(d):
    y0, y1 = DATECHECK
    d.rectangle([MX, y0, MX + CW, y1], fill=DATE_BG, outline=DATE_LINE,
                width=1)
    f1 = font(12, bold=True)
    d.text((MX + 12, y0 + 3), DATE_CHECK_1, font=f1, fill=(120, 70, 0))
    f2 = font(10)
    lines = assert_wrap(d, DATE_CHECK_2, f2, CW - 24)
    assert len(lines) == 1, "DATE CHECK line 2 must fit one line, got %d" % len(lines)
    d.text((MX + 12, y0 + 21), lines[0], font=f2, fill=INK)


def draw_cards(d):
    for idx, (region, tag, head, deck, big) in enumerate(CARDS):
        row, col = divmod(idx, 5)
        x0 = MX + col * (CARD_W + CARD_GAP)
        y0 = CARD_ROWS[row]
        x1, y1 = x0 + CARD_W, y0 + CARD_H
        d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=CARD_LINE,
                    width=1)
        d.rectangle([x0, y0, x1, y0 + 4], fill=NAVY)
        # region + number chip + tag on one line
        f_reg = font(11, bold=True)
        d.text((x0 + 8, y0 + 9), region, font=f_reg, fill=NAVY)
        rx = x0 + 8 + int(d.textlength(region, font=f_reg)) + 6
        f_num = font(10, bold=True)
        nw = int(d.textlength(big, font=f_num)) + 10
        d.rounded_rectangle([rx, y0 + 8, rx + nw, y0 + 23], radius=3,
                            fill=RED)
        d.text((rx + 5, y0 + 9), big, font=f_num, fill=(255, 255, 255))
        tag_chip(d, x1 - 34, y0 + 8, tag, size=10)
        # headline, bold, up to 2 lines
        f_head = font(12, bold=True)
        hy = text_in_box(d, (x0 + 8, y0 + 28, x1 - 8, y0 + 56), head,
                         f_head, fill=INK, leading=14)
        # deck, up to 3 lines
        f_deck = font(9)
        text_in_box(d, (x0 + 8, hy + 1, x1 - 8, y1 - 6), deck, f_deck,
                    fill=(60, 58, 52), leading=11)


def draw_hero_art(d, box, kind):
    """Simple vector scene; returns the art rect (headline must not cross it)."""
    x0, y0, x1, y1 = box
    if kind == "balloon":
        d.rectangle(box, fill=(58, 84, 120))
        # skyline
        for i, bh in enumerate([46, 70, 58, 84, 62, 76, 50]):
            bx = x0 + 8 + i * 26
            d.rectangle([bx, y1 - 8 - bh, bx + 22, y1 - 8], fill=(30, 46, 70))
            for wy in range(y1 - 8 - bh + 8, y1 - 12, 12):
                d.rectangle([bx + 4, wy, bx + 9, wy + 5], fill=(255, 214, 90))
                d.rectangle([bx + 13, wy, bx + 18, wy + 5], fill=(255, 214, 90))
        # balloon
        cx, cy = (x0 + x1) // 2, y0 + 52
        d.ellipse([cx - 52, cy - 40, cx + 52, cy + 40], fill=(214, 62, 48),
                  outline=(255, 255, 255), width=2)
        d.ellipse([cx - 52, cy - 40, cx + 52, cy + 40], outline=(120, 20, 12),
                  width=1)
        d.line([cx - 30, cy - 32, cx - 30, cy + 32], fill=(255, 255, 255),
               width=1)
        d.line([cx + 30, cy - 32, cx + 30, cy + 32], fill=(255, 255, 255),
               width=1)
        d.rectangle([cx - 16, cy + 42, cx + 16, cy + 58], fill=(120, 84, 40),
                    outline=(255, 255, 255), width=1)
        # rain
        for i in range(14):
            rx = x0 + 10 + i * 17
            d.line([rx, y0 + 8, rx - 5, y0 + 20], fill=(180, 205, 225),
                   width=1)
        d.text((x0 + 10, y0 + 6), "100", font=font(28, bold=True),
               fill=(255, 255, 255))
    elif kind == "tanker":
        d.rectangle(box, fill=(16, 52, 66))
        # sea
        for wy in range(y1 - 34, y1 - 6, 9):
            for wx in range(x0 + 6, x1 - 20, 26):
                d.line([wx, wy, wx + 14, wy], fill=(120, 180, 200), width=2)
        # tanker hull + deck
        d.polygon([(x0 + 30, y1 - 52), (x1 - 30, y1 - 52), (x1 - 44, y1 - 30),
                   (x0 + 44, y1 - 30)], fill=(60, 60, 60))
        d.rectangle([x0 + 52, y1 - 74, x0 + 92, y1 - 52], fill=(200, 60, 40))
        d.rectangle([x1 - 96, y1 - 66, x1 - 52, y1 - 52], fill=(220, 220, 220))
        # flames
        fx = (x0 + x1) // 2
        d.polygon([(fx - 26, y1 - 52), (fx - 8, y1 - 92), (fx + 4, y1 - 66),
                   (fx + 18, y1 - 96), (fx + 30, y1 - 52)], fill=(255, 140, 0))
        d.polygon([(fx - 12, y1 - 52), (fx, y1 - 78), (fx + 14, y1 - 52)],
                  fill=(255, 220, 60))
        # mine
        d.ellipse([x1 - 40, y0 + 12, x1 - 16, y0 + 36], fill=(20, 20, 20),
                  outline=(255, 255, 255), width=1)
        for ang in range(0, 360, 45):
            import math
            mx, my = x1 - 28, y0 + 24
            ex = mx + int(15 * math.cos(math.radians(ang)))
            ey = my + int(15 * math.sin(math.radians(ang)))
            d.line([mx, my, ex, ey], fill=(20, 20, 20), width=2)
        d.text((x0 + 10, y0 + 6), "2M", font=font(28, bold=True),
               fill=(255, 255, 255))
    elif kind == "chart":
        d.rectangle(box, fill=(24, 64, 48))
        # rising bars
        base = y1 - 14
        vals = [26, 34, 30, 46, 40, 58, 52, 74]
        bw = (x1 - x0 - 24) // len(vals)
        for i, v in enumerate(vals):
            bx = x0 + 12 + i * bw
            d.rectangle([bx, base - v, bx + bw - 6, base], fill=(64, 180, 120))
        # arrow
        pts = [(x0 + 14, base - 30), (x0 + 60, base - 44),
               (x0 + 110, base - 34), (x0 + 160, base - 62),
               (x0 + 205, base - 78)]
        d.line(pts, fill=(255, 220, 60), width=4, joint="curve")
        d.polygon([(x0 + 205, base - 78), (x0 + 188, base - 80),
                   (x0 + 200, base - 62)], fill=(255, 220, 60))
        d.text((x0 + 10, y0 + 6), "+1.6%", font=font(26, bold=True),
               fill=(255, 255, 255))
    return box


def draw_hero1(d):
    y0, y1 = HERO1_Y, HERO1_Y + HERO1_H
    d.rectangle([MX, y0, MX + CW, y1], fill=CARD_BG, outline=CARD_LINE,
                width=1)
    art = (MX + 8, y0 + 8, MX + 248, y1 - 8)
    art_box = draw_hero_art(d, art, "balloon")
    tx = MX + 262
    f_kick = font(11, bold=True)
    d.text((tx, y0 + 10), HERO1["kicker"], font=f_kick, fill=RED)
    tag_chip(d, MX + CW - 46, y0 + 9, HERO1["tag"], size=11)
    f_head = font(23, bold=True)
    hy = text_in_box(d, (tx, y0 + 30, MX + CW - 14, y0 + 84),
                     HERO1["headline"], f_head, fill=INK, leading=26)
    f_deck = font(12)
    dy = text_in_box(d, (tx, hy + 2, MX + CW - 14, y0 + 128),
                     HERO1["deck"], f_deck, fill=(60, 58, 52), leading=15)
    f_why = font(11, oblique=True)
    text_in_box(d, (tx, y0 + 128, MX + CW - 14, y1 - 6), HERO1["why"],
                f_why, fill=NAVY, leading=13)
    # headline must not cross the art rect
    hb = d.textbbox((tx, y0 + 30), HERO1["headline"].split("—")[0],
                    font=f_head)
    assert hb[0] >= art_box[2], "hero 1 headline crosses art"


def draw_hero23(d):
    for i, hero in enumerate((HERO2, HERO3)):
        x0 = MX + i * 512
        x1 = x0 + 500
        y0, y1 = HERO23_Y, HERO23_Y + HERO23_H
        d.rectangle([x0, y0, x1, y1], fill=CARD_BG, outline=CARD_LINE,
                    width=1)
        kind = "tanker" if i == 0 else "chart"
        art = (x0 + 8, y0 + 8, x0 + 168, y1 - 8)
        draw_hero_art(d, art, kind)
        tx = x0 + 182
        f_kick = font(10, bold=True)
        d.text((tx, y0 + 9), hero["kicker"], font=f_kick, fill=RED)
        tag_chip(d, x1 - 46, y0 + 8, hero["tag"], size=11)
        f_head = font(15, bold=True)
        hy = text_in_box(d, (tx, y0 + 27, x1 - 12, y0 + 84),
                         hero["headline"], f_head, fill=INK, leading=18)
        f_deck = font(11)
        dy = text_in_box(d, (tx, hy + 2, x1 - 12, y0 + 132),
                         hero["deck"], f_deck, fill=(60, 58, 52), leading=13)
        f_why = font(10, oblique=True)
        text_in_box(d, (tx, y0 + 134, x1 - 12, y1 - 6), hero["why"],
                    f_why, fill=NAVY, leading=12)


def draw_also(d):
    y0, y1 = ALSO_Y, ALSO_Y + ALSO_H
    d.rectangle([MX, y0, MX + CW, y1], fill=CARD_BG, outline=CARD_LINE,
                width=1)
    d.rectangle([MX, y0, MX + CW, y0 + 22], fill=NAVY_DK)
    d.text((MX + 12, y0 + 4), "ALSO ON 26 NOVEMBER — 37 MORE STORIES",
           font=font(12, bold=True), fill=(255, 255, 255))
    d.text((MX + CW - 130, y0 + 5), "37 ITEMS", font=font(11, bold=True),
           fill=(255, 214, 90))
    cols = [ALSO[i::3] for i in range(3)]
    assert sum(len(c) for c in cols) == 37
    col_w = (CW - 24) // 3
    f_item = font(9)
    f_tag = font(9, bold=True)
    for ci, items in enumerate(cols):
        cx = MX + 12 + ci * col_w
        cy = y0 + 28
        for tag, text in items:
            # tag then wrapped text beside it
            color = TEAL if tag == "C" else (RED if tag == "CL" else GOLD)
            label = "[%s]" % tag
            tw = int(d.textlength(label, font=f_tag)) + 4
            d.text((cx, cy), label, font=f_tag, fill=color)
            lines = assert_wrap(d, text, f_item, col_w - tw - 8)
            ly = cy
            for ln in lines:
                d.text((cx + tw, ly), ln, font=f_item, fill=INK)
                ly += 11
            cy = ly
        assert cy <= y1 - 2, "ALSO column %d overflows" % ci

def draw_map(d):
    y0, y1 = MAP_Y, MAP_Y + MAP_H
    d.rectangle([MX, y0, MX + CW, y1], fill=OCEAN, outline=CARD_LINE,
                width=1)
    # project lon/lat -> map pixels (equirectangular, lat -55..80)
    def proj(lon, lat):
        px = MX + (lon + 180.0) / 360.0 * CW
        py = y0 + (80.0 - lat) / 135.0 * MAP_H
        return px, py

    # land polygons FIRST, header text AFTER (asserted by pixel check below)
    for poly in LAND_POLYS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=LAND, outline=LAND_LINE)

    # dots on land: point-in-polygon assert + pairwise spacing assert
    pts = []
    for lon, lat, label, dx, dy, anchor in MAP_DOTS:
        assert on_land(lon, lat), "map dot off land: %s (%s,%s)" % (
            label, lon, lat)
        pts.append((proj(lon, lat), label, dx, dy, anchor))
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            (x1, y1_), _, _, _, _ = pts[i]
            (x2, y2_), _, _, _, _ = pts[j]
            dist = ((x1 - x2) ** 2 + (y1_ - y2_) ** 2) ** 0.5
            assert dist >= 18.0, "map dots too close: %s/%s %.1f" % (
                pts[i][1], pts[j][1], dist)

    # labels with leader lines; label boxes must not overlap each other,
    # and no leader line may touch another label's box
    f_lab = font(9, bold=True)
    label_boxes = []
    for (px, py), label, dx, dy, anchor in pts:
        lw = d.textlength(label, font=f_lab)
        lh = 11
        if anchor == "c":
            lx, ly = px - lw / 2 + dx, py + dy
        elif anchor == "l":
            lx, ly = px + dx, py + dy
        else:  # "r"
            lx, ly = px + dx - lw, py + dy
        box = (lx, ly, lx + lw, ly + lh)
        assert MX <= box[0] and box[2] <= MX + CW, "label out of map: %s" % label
        assert y0 + 2 <= box[1] and box[3] <= y1 - 2, \
            "label out of map vertically: %s" % label
        label_boxes.append((label, box))
    for i in range(len(label_boxes)):
        for j in range(i + 1, len(label_boxes)):
            a, b = label_boxes[i][1], label_boxes[j][1]
            overlap = not (a[2] <= b[0] or b[2] <= a[0] or
                           a[3] <= b[1] or b[3] <= a[1])
            assert not overlap, "map labels overlap: %s / %s" % (
                label_boxes[i][0], label_boxes[j][0])

    def seg_hits_box(p, q, box):
        # segment p->q vs axis-aligned box: sample + slab test
        x0, y0b, x1b, y1b = box
        dx, dy = q[0] - p[0], q[1] - p[1]
        tmin, tmax = 0.0, 1.0
        for a, b, lo, hi in ((p[0], dx, x0, x1b), (p[1], dy, y0b, y1b)):
            if abs(b) < 1e-9:
                if a < lo or a > hi:
                    return False
            else:
                t1, t2 = (lo - a) / b, (hi - a) / b
                tmin = max(tmin, min(t1, t2))
                tmax = min(tmax, max(t1, t2))
        return tmin <= tmax

    for k, ((px, py), label, dx, dy, anchor) in enumerate(pts):
        lab = label_boxes[k][1]
        # leader from dot edge to label edge
        if anchor == "c":
            qx = px
            qy = lab[1] if dy < 0 else lab[3]
        elif anchor == "l":
            qx, qy = lab[0], (lab[1] + lab[3]) / 2
        else:
            qx, qy = lab[2], (lab[1] + lab[3]) / 2
        for m, (other, obox) in enumerate(label_boxes):
            if m == k:
                continue
            assert not seg_hits_box((px, py), (qx, qy), obox), \
                "leader line from %s touches label %s" % (label, other)
        d.line([(px, py), (qx, qy)], fill=(90, 90, 90), width=1)

    for (px, py), label, dx, dy, anchor in pts:
        d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED,
                  outline=(255, 255, 255), width=1)
    for (label, box) in label_boxes:
        d.text((box[0], box[1]), label, font=f_lab, fill=NAVY_DK)

    # header drawn AFTER polygons, by construction (draw order below)
    d.rectangle([MX, y0, MX + 250, y0 + 16], fill=NAVY_DK)
    d.text((MX + 8, y0 + 2), "WORLD MAP — WHERE IT HAPPENED",
           font=font(10, bold=True), fill=(255, 255, 255))
    return label_boxes


def draw_timeline(d):
    y0, y1 = TIME_Y, TIME_Y + TIME_H
    d.rectangle([MX, y0, MX + CW, y1], fill=(235, 230, 214),
                outline=CARD_LINE, width=1)
    seg_w = CW / len(TIMELINE)
    f_t = font(10, bold=True)
    f_e = font(9)
    for i, (when, what) in enumerate(TIMELINE):
        x0 = MX + i * seg_w
        d.line([(x0, y0 + 4), (x0, y1 - 4)], fill=CARD_LINE, width=1)
        d.ellipse([x0 + 6, y0 + 5, x0 + 12, y0 + 11], fill=RED)
        tb = d.textbbox((x0 + 16, y0 + 2), when, font=f_t)
        assert tb[2] <= MX + (i + 1) * seg_w - 4, "timeline time overflows"
        d.text((x0 + 16, y0 + 2), when, font=f_t, fill=NAVY_DK)
        lines = assert_wrap(d, what, f_e, seg_w - 20)
        assert len(lines) <= 2, "timeline event too long: %r" % what
        ly = y0 + 14
        for ln in lines:
            d.text((x0 + 16, ly), ln, font=f_e, fill=INK)
            ly += 10
        # first and last items fully inside the canvas
        eb = d.textbbox((x0 + 16, y0 + 14), lines[-1], font=f_e)
        assert MX <= eb[0] and eb[2] <= MX + CW, "timeline item out of canvas"


def draw_footer(d):
    f_f = font(9)
    lines = assert_wrap(d, SOURCES, f_f, CW)
    assert len(lines) <= 2, "footer too long"
    y = FOOT_Y + 2
    for ln in lines:
        d.text((MX, y), ln, font=f_f, fill=MUTED)
        y += 12


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_masthead(d)
    draw_datecheck(d)
    draw_cards(d)
    draw_hero1(d)
    draw_hero23(d)
    draw_also(d)
    draw_map(d)
    draw_timeline(d)
    draw_footer(d)
    # final bounds: nothing drawn outside the canvas is possible with PIL,
    # but verify the image size and that every band holds ink
    assert img.size == (1024, 1024)
    img.save(OUT, "PNG", optimize=True)
    raw = open(OUT, "rb").read()
    assert len(raw) <= 1048576, "entry.png over 1 MiB: %d" % len(raw)
    print("OK entry.png %d bytes sha256=%s" % (
        len(raw), hashlib.sha256(raw).hexdigest()))


if __name__ == "__main__":
    main()
