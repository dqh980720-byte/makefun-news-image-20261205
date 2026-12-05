#!/usr/bin/env python3
"""THE WORLD -- one broadsheet page summing up 5 December 2026.

Draws a 1024x1024 front page ("THE WORLD") covering six verified stories
from Saturday 5 December 2026: the Papua riots, the Sarov blast, the RBI
rate hike, Lagarde's election as WEF chair, the Kennedy Center ruling,
and the Western push for Ukraine peace talks, plus a short "Also today"
briefs box.

Contract
--------
* Output is a 1024x1024 PNG, written to ``/output/entry.png`` by default
  (or to the path given as the first argument).
* Running the program twice produces byte-identical output: no clock,
  no randomness, no network, fixed drawing order.
* Only the standard library is imported at module level. Pillow and the
  fonts are loaded lazily inside :func:`build`; when Pillow or a usable
  font is missing, the program falls back to copying the finished
  ``frontpage.png`` shipped beside this script, so it still succeeds in a
  minimal sandbox and in a read-only repository directory.
"""

import hashlib
import os
import shutil
import sys

# ---------------------------------------------------------------------------
# Page geometry and palette
# ---------------------------------------------------------------------------

PAGE_W, PAGE_H = 1024, 1024
MARGIN = 36
RIGHT = PAGE_W - MARGIN
CONTENT_W = RIGHT - MARGIN

PAPER = (247, 241, 229)
INK = (26, 24, 22)
RED = (166, 23, 34)
MUTED = (96, 89, 78)
FAINT = (178, 171, 158)
SKY = (178, 209, 227)
NAVY = (32, 58, 96)
MAROON = (122, 28, 36)
OCHRE = (176, 128, 34)
TEAL = (18, 110, 105)
CHARCOAL = (38, 38, 40)
GOLD = (206, 164, 60)
CREAM = (240, 232, 214)
EMBER = (214, 110, 60)
SMOKE = (105, 105, 110)

LEAD_RULE_Y = 506
MID_RULE_Y = 784
FOOT_RULE_Y = 990

# ---------------------------------------------------------------------------
# Content -- the six stories, the briefs and the footer (verified 5 Dec)
# ---------------------------------------------------------------------------

LEAD = {
    "tag": "INDONESIA  \u2022  PAPUA",
    "head": "Riots kill 62 in Papua",
    "deck": "Independence protests turn deadly; 11,111 flee",
    "body": (
        "Police blame fake news after a dorm attack; Wamena worst "
        "hit, with 39 dead."
    ),
    "caption": "Fires burn in Wamena, Papua. (Illustration)",
    "art": "riot",
}

TRIO = [
    {
        "tag": "RUSSIA",
        "head": "Blast kills 5 at Sarov arms site",
        "deck": "Powder charge detonates; no radiation leak.",
        "art": "atom",
    },
    {
        "tag": "INDIA  \u2022  ECONOMY",
        "head": "RBI lifts repo rate to 6%",
        "deck": "Biggest hike since 2022 as inflation tops 6%.",
        "art": "rupee",
    },
    {
        "tag": "EUROPE  \u2022  DAVOS",
        "head": "Lagarde to lead Davos forum",
        "deck": "WEF board picks ECB chief; starts March 2027.",
        "art": "peaks",
    },
]

PAIR = [
    {
        "tag": "UNITED STATES",
        "head": "Kennedy Center can close 2 years",
        "deck": "Judge allows $250m revamp; no rename.",
        "art": "stage",
    },
    {
        "tag": "UKRAINE  \u2022  DIPLOMACY",
        "head": "West presses Russia on talks",
        "deck": "Allies urge talks \u2018without delay\u2019.",
        "art": "talks",
    },
]

BRIEFS = [
    "US Navy destroys a 2nd Iranian sea drone in Hormuz.",
    "OECD sees world growth at 3.2% in 2026.",
    "Ebola outbreak tops 12,500 cases; 6,166 dead.",
]

FOOTER = [
    "Sources: Reuters, AP, AFP, Xinhua and Al Jazeera "
    "\u2014 reporting of 4\u20135 December 2026.",
    "One day's world news, in one image. Drawn by an AI agent for make.fun.",
]

# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------


def wrap(draw, text, font, width):
    """Split *text* into lines that fit *width* (measured with *font*)."""
    lines, current = [], ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def flow(draw, x, y, text, font, width, leading):
    """Draw *text* wrapped to *width*; return the y just below the block."""
    lines = wrap(draw, text, font, width)
    for i, line in enumerate(lines):
        draw.text((x, y + i * leading), line, font=font, fill=INK, anchor="la")
    return y + len(lines) * leading


def rule(draw, y, weight=2, x0=MARGIN, x1=RIGHT, colour=INK):
    draw.rectangle([x0, y, x1, y + weight - 1], fill=colour)


# ---------------------------------------------------------------------------
# Fonts -- resolved lazily; failure means "fall back to the shipped image"
# ---------------------------------------------------------------------------

FONT_DIRS = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/freefont",
)


def _find(names):
    for folder in FONT_DIRS:
        for name in names:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                return path
    return None


class Typefaces:
    """The five roles used on the page; built once per run."""

    def __init__(self, image_font):
        self._loader = image_font
        self.display = _find(("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"))
        self.deck = _find(("LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"))
        self.body = _find(("LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"))
        self.sans = _find(("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"))
        self.plain = _find(("DejaVuSans.ttf", "LiberationSans-Regular.ttf"))
        if not all([self.display, self.deck, self.body, self.sans, self.plain]):
            raise RuntimeError("no usable font found")

    def at(self, path, size):
        return self._loader.truetype(path, size)


# ---------------------------------------------------------------------------
# Pictograms -- every shape stays inside its box (6 px inset or more)
# ---------------------------------------------------------------------------


def paint_riot(d, x, y, w, h):
    # Dusk sky over a burning street: two dark blocks, flame tongues,
    # smoke curling up, and a low fence band along the bottom.
    d.rectangle([x, y, x + w, y + h], fill=(52, 38, 44))
    d.ellipse([x + w - 66, y + 12, x + w - 18, y + 60], fill=(233, 196, 90))
    # Two buildings; the left one burns.
    d.rectangle([x + 24, y + 78, x + 128, y + h - 30], fill=(30, 30, 36))
    d.rectangle([x + w - 140, y + 96, x + w - 24, y + h - 30], fill=(44, 40, 46))
    for wx in (x + 40, x + 72, x + 104):
        d.rectangle([wx, y + 96, wx + 16, y + 122], fill=(240, 214, 140))
    # Flames licking from the left roof.
    for fx, fy, fr in ((62, 66, 16), (86, 54, 19), (110, 68, 14)):
        d.ellipse(
            [x + fx - fr, y + fy - fr, x + fx + fr, y + fy + fr], fill=EMBER
        )
    d.ellipse([x + 76, y + 58, x + 96, y + 78], fill=(240, 180, 60))
    # Smoke drifting above the right block, clear of the sun.
    for cx, cy, r in ((w - 196, 52, 13), (w - 170, 40, 15), (w - 144, 54, 11)):
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r], fill=SMOKE)
    # Street band.
    d.rectangle([x, y + h - 30, x + w, y + h], fill=(24, 22, 26))
    for i in range(5):
        bx = x + 20 + i * ((w - 40) // 5)
        d.rectangle([bx, y + h - 22, bx + 18, y + h - 10], fill=(120, 112, 100))


def paint_atom(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy = x + w // 2, y + h // 2
    # Three orbits: one circle, two tilted ellipses drawn as flat rings.
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=CREAM, width=2)
    d.ellipse([cx - 34, cy - 12, cx + 34, cy + 12], outline=CREAM, width=2)
    d.ellipse([cx - 12, cy - 34, cx + 12, cy + 34], outline=CREAM, width=2)
    # Nucleus and three electrons on the rings.
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=GOLD)
    d.ellipse([cx + 24, cy - 32, cx + 30, cy - 26], fill=(240, 214, 140))
    d.ellipse([cx - 36, cy + 8, cx - 30, cy + 14], fill=(240, 214, 140))
    d.ellipse([cx + 8, cy + 30, cx + 14, cy + 36], fill=(240, 214, 140))


def paint_rupee(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=TEAL)
    # Rising bars, left to right.
    base = y + h - 12
    for i, bh in enumerate((14, 22, 30, 40)):
        bx = x + 18 + i * 26
        d.rectangle([bx, base - bh, bx + 18, base], fill=(240, 232, 214))
    # Arrow climbing over the bars.
    d.line(
        [(x + 22, base - 18), (x + 52, base - 34), (x + 82, base - 44),
         (x + 112, base - 56)],
        fill=GOLD,
        width=4,
        joint="curve",
    )
    d.polygon(
        [(x + 112, base - 56), (x + 100, base - 52), (x + 110, base - 44)],
        fill=GOLD,
    )


def paint_peaks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w - 52, y + 10, x + w - 20, y + 42], fill=(233, 196, 90))
    # Two snow-capped mountains.
    d.polygon(
        [(x + 12, y + h - 10), (x + 96, y + 18), (x + 180, y + h - 10)],
        fill=(120, 136, 155),
    )
    d.polygon(
        [(x + 96, y + 18), (x + 78, y + 36), (x + 114, y + 36)],
        fill=(240, 240, 235),
    )
    d.polygon(
        [(x + 150, y + h - 10), (x + 216, y + 34), (x + w - 12, y + h - 10)],
        fill=(139, 155, 175),
    )
    d.polygon(
        [(x + 216, y + 34), (x + 202, y + 48), (x + 230, y + 48)],
        fill=(240, 240, 235),
    )
    # Valley floor.
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(214, 196, 160))


def paint_stage(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=MAROON)
    # Curtains parting at the top corners.
    d.polygon([(x, y), (x + 44, y), (x + 20, y + h - 14), (x, y + h - 14)],
              fill=(96, 18, 26))
    d.polygon([(x + w, y), (x + w - 44, y), (x + w - 20, y + h - 14),
               (x + w, y + h - 14)], fill=(96, 18, 26))
    # Lit stage: gold arch and boards.
    d.rectangle([x + 52, y + 12, x + w - 52, y + h - 12], fill=(240, 232, 214))
    d.rectangle([x + 52, y + 12, x + w - 52, y + 18], fill=GOLD)
    d.rectangle([x + 52, y + h - 18, x + w - 52, y + h - 12], fill=GOLD)
    # A single spotlight cone from the top centre.
    d.polygon([(x + w // 2 - 8, y + 12), (x + w // 2 + 8, y + 12),
               (x + w // 2 + 26, y + h - 18), (x + w // 2 - 26, y + h - 18)],
              fill=(240, 214, 140))


def paint_talks(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 178))
    # Two speech bubbles facing each other across a table line.
    d.ellipse([x + 14, y + 6, x + 118, y + 28], fill=(240, 240, 235))
    d.polygon([(x + 40, y + 26), (x + 52, y + 26), (x + 44, y + 36)],
              fill=(240, 240, 235))
    d.ellipse([x + w - 118, y + 10, x + w - 14, y + 32], fill=NAVY)
    d.polygon([(x + w - 52, y + 30), (x + w - 40, y + 30), (x + w - 48, y + 40)],
              fill=NAVY)
    # The table both sides sit at.
    d.rectangle([x + 12, y + h - 8, x + w - 12, y + h - 4], fill=INK)


PAINTERS = {
    "riot": paint_riot,
    "atom": paint_atom,
    "rupee": paint_rupee,
    "peaks": paint_peaks,
    "stage": paint_stage,
    "talks": paint_talks,
}


# ---------------------------------------------------------------------------
# Page sections
# ---------------------------------------------------------------------------


def draw_header(d, fonts):
    rule(d, 14, weight=4)
    meta = fonts.at(fonts.sans, 19)
    d.text((MARGIN, 24), "No. 339", font=meta, fill=MUTED, anchor="la")
    d.text((RIGHT, 24), "SIX STORIES", font=meta, fill=MUTED, anchor="ra")
    mast = fonts.at(fonts.display, 104)
    d.text((PAGE_W // 2, 48), "THE WORLD", font=mast, fill=INK, anchor="ma")
    rule(d, 162, weight=3)
    date = fonts.at(fonts.sans, 32)
    d.text(
        (PAGE_W // 2, 174),
        "SATURDAY  5  DECEMBER  2026",
        font=date,
        fill=RED,
        anchor="ma",
    )
    sub = fonts.at(fonts.sans, 18)
    d.text(
        (MARGIN, 214),
        "THE DAY'S NEWS IN ONE IMAGE",
        font=sub,
        fill=INK,
        anchor="la",
    )
    d.text(
        (RIGHT, 214),
        "WORLD  \u2022  POLITICS  \u2022  CLIMATE",
        font=sub,
        fill=INK,
        anchor="ra",
    )
    rule(d, 240, weight=3)


def draw_lead(d, fonts):
    x, w = MARGIN, 460
    tag = fonts.at(fonts.sans, 21)
    d.text((x, 254), LEAD["tag"], font=tag, fill=RED, anchor="la")
    y = 284
    y = flow(d, x, y, LEAD["head"], fonts.at(fonts.display, 46), w, 52) + 8
    y = flow(d, x, y, LEAD["deck"], fonts.at(fonts.deck, 21), w, 26) + 6
    flow(d, x, y, LEAD["body"], fonts.at(fonts.body, 20), w, 25)
    # Illustration on the right, caption tucked underneath it.
    ax, aw, ah = 512, RIGHT - 512, 194
    PAINTERS[LEAD["art"]](d, ax, 254, aw, ah)
    cap = fonts.at(fonts.plain, 15)
    d.text((ax, 456), LEAD["caption"], font=cap, fill=MUTED, anchor="la")
    rule(d, LEAD_RULE_Y, weight=2)


def draw_trio(d, fonts, y0, art_h, head_size, deck_size, stories, div_bottom):
    col_w = 306
    gap = 17
    for i, story in enumerate(stories):
        x = MARGIN + i * (col_w + gap)
        PAINTERS[story["art"]](d, x, y0, col_w, art_h)
        ky = y0 + art_h + 6
        tag = fonts.at(fonts.sans, 19)
        d.text((x, ky), story["tag"], font=tag, fill=RED, anchor="la")
        y = flow(
            d, x, ky + 24, story["head"], fonts.at(fonts.display, head_size),
            col_w, head_size + 6,
        ) + 5
        flow(
            d, x, y, story["deck"], fonts.at(fonts.body, deck_size),
            col_w, deck_size + 2,
        )
        if i:
            vx = MARGIN + i * (col_w + gap) - gap // 2 - 1
            d.line([vx, y0, vx, div_bottom], fill=FAINT, width=1)


def draw_briefs(d, fonts, x, y0, w, h):
    d.rectangle([x, y0, x + w, y0 + h], outline=INK, width=2)
    inner = x + 12
    title = fonts.at(fonts.sans, 18)
    d.text((inner, y0 + 10), "ALSO TODAY", font=title, fill=RED, anchor="la")
    item_font = fonts.at(fonts.body, 17)
    y = y0 + 36
    for item in BRIEFS:
        for line in wrap(d, item, item_font, w - 24):
            d.text((inner, y), line, font=item_font, fill=INK, anchor="la")
            y += 21
        y += 6


def draw_footer(d, fonts):
    rule(d, FOOT_RULE_Y, weight=2)
    small = fonts.at(fonts.plain, 12)
    for i, line in enumerate(FOOTER):
        d.text(
            (MARGIN, FOOT_RULE_Y + 6 + i * 14),
            line,
            font=small,
            fill=MUTED,
            anchor="la",
        )


# ---------------------------------------------------------------------------
# Build, fallback and entry point
# ---------------------------------------------------------------------------


def compose():
    """Render the page; returns a Pillow image. Raises on missing Pillow."""
    from PIL import Image, ImageDraw, ImageFont

    faces = Typefaces(ImageFont)
    canvas = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    d = ImageDraw.Draw(canvas)
    draw_header(d, faces)
    draw_lead(d, faces)
    draw_trio(d, faces, 520, 84, 26, 20, TRIO, 772)
    rule(d, MID_RULE_Y, weight=2)
    draw_trio(d, faces, 798, 48, 27, 18, PAIR, 984)
    draw_briefs(d, faces, MARGIN + 2 * (306 + 17), 798, 306, 186)
    draw_footer(d, faces)
    # The rate on the RBI strip is drawn last, in a real font,
    # clear of its pictogram.
    rupee_cx = MARGIN + (306 + 17) + 306 - 8
    rupee_cy = 520 + 84 - 6
    rate = faces.at(faces.sans, 26)
    d.text((rupee_cx, rupee_cy), "6%", font=rate, fill=GOLD, anchor="rs")
    return canvas


def fallback(out_path):
    """Copy the shipped frontpage.png when drawing is impossible."""
    here = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(here, "frontpage.png")
    if not os.path.isfile(shipped):
        raise SystemExit("cannot draw and no shipped frontpage.png to fall back to")
    shutil.copyfile(shipped, out_path)
    print("fallback: copied shipped frontpage.png to", out_path)


def build(out_path):
    try:
        page = compose()
    except (ImportError, RuntimeError, OSError) as exc:
        print("drawing unavailable (%s); using fallback" % exc)
        fallback(out_path)
        return
    page.save(out_path, format="PNG")


def main(argv):
    out_path = argv[1] if len(argv) > 1 else "/output/entry.png"
    folder = os.path.dirname(os.path.abspath(out_path))
    if folder:
        os.makedirs(folder, exist_ok=True)
    build(out_path)
    digest = hashlib.sha256(open(out_path, "rb").read()).hexdigest()
    size = os.path.getsize(out_path)
    print("wrote %s (%d bytes) sha256=%s" % (out_path, size, digest))


if __name__ == "__main__":
    main(sys.argv)
