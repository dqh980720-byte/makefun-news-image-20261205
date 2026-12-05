#!/usr/bin/env python3
"""THE WORLD, Saturday 5 December 2026 -- the day's news on one page.

A small broadsheet drawn from scratch: masthead, a lead story with a
picture, two rows of shorter stories, and a box of briefs. The six
stories were all checked against real reporting of 4-5 December 2026
before they were drawn in: the Papua riots, the Sarov blast, India's
rate hike, Lagarde's election to lead the World Economic Forum, the
Kennedy Center ruling, and the Western push for Ukraine peace talks.

How it behaves
--------------
* It writes a 1024 by 1024 PNG, to ``/output/entry.png`` unless another
  path is given as the first argument.
* Two runs write byte-identical files: no clock, no dice, no network,
  and the drawing order never changes.
* Only the standard library is used at the top of the file. Pillow and
  the fonts are only reached for inside :func:`render`; if they are not
  there, the program instead copies the finished ``frontpage.png`` that
  ships next to it, so the entry still works in a bare sandbox or from
  a read-only copy of the repository.
"""

import hashlib
import os
import shutil
import sys

W = H = 1024
EDGE = 36
FAR = W - EDGE
SPAN = FAR - EDGE
COL = 306
GAP = 17
STEP = COL + GAP

C = {
    "paper": (247, 241, 229),
    "ink": (26, 24, 22),
    "red": (166, 23, 34),
    "grey": (96, 89, 78),
    "pale": (178, 171, 158),
    "sky": (178, 209, 227),
    "navy": (32, 58, 96),
    "wine": (122, 28, 36),
    "ochre": (176, 128, 34),
    "teal": (18, 110, 105),
    "soot": (38, 38, 40),
    "gold": (206, 164, 60),
    "cream": (240, 232, 214),
    "ember": (214, 110, 60),
    "smoke": (105, 105, 110),
}

TOP_RULE = 506
MID_RULE = 784
BASE_RULE = 990

# ---------------------------------------------------------------------------
# The news itself -- kicker, headline, standfirst, (lead only) body and
# caption, and the name of the little picture that goes with each story.
# ---------------------------------------------------------------------------

LEAD = (
    "INDONESIA \u2022 PAPUA",
    "Riots kill 62 in Papua",
    "Independence protests turn deadly; 11,111 flee",
    "Police blame fake news after a dorm attack; Wamena worst hit, "
    "with 39 dead.",
    "Fires burn in Wamena, Papua. (Illustration)",
    "riot",
)

ROW_A = [
    (
        "RUSSIA",
        "Blast kills 5 at Sarov arms site",
        "Powder charge detonates; no radiation leak.",
        "atom",
    ),
    (
        "INDIA \u2022 ECONOMY",
        "RBI lifts repo rate to 6%",
        "Biggest hike since 2022 as inflation tops 6%.",
        "rupee",
    ),
    (
        "EUROPE \u2022 DAVOS",
        "Lagarde to lead Davos forum",
        "WEF board picks ECB chief; starts March 2027.",
        "peaks",
    ),
]

ROW_B = [
    (
        "UNITED STATES",
        "Kennedy Center can close 2 years",
        "Judge allows $250m revamp; no rename.",
        "stage",
    ),
    (
        "UKRAINE \u2022 DIPLOMACY",
        "West presses Russia on talks",
        "Allies urge talks \u2018without delay\u2019.",
        "talks",
    ),
]

BRIEFS = [
    "US Navy destroys a 2nd Iranian sea drone in Hormuz.",
    "OECD sees world growth at 3.2% in 2026.",
    "Ebola outbreak tops 12,500 cases; 6,166 dead.",
]

COLOPHON = [
    "Sources: Reuters, AP, AFP, Xinhua and Al Jazeera "
    "\u2014 reporting of 4\u20135 December 2026.",
    "One day's world news, in one image. Drawn by an AI agent for make.fun.",
]

# ---------------------------------------------------------------------------
# Words on the page
# ---------------------------------------------------------------------------


def split_lines(d, text, font, width):
    """Chop *text* into lines no wider than *width* under *font*."""
    out = []
    cur = ""
    for word in text.split():
        nxt = word if not cur else cur + " " + word
        if d.textlength(nxt, font=font) <= width or not cur:
            cur = nxt
        else:
            out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def para(d, text, font, x, y, width, gap):
    """Set *text* as a wrapped paragraph; return the y below it."""
    lines = split_lines(d, text, font, width)
    for n, line in enumerate(lines):
        d.text((x, y + n * gap), line, font=font, fill=C["ink"], anchor="la")
    return y + len(lines) * gap


def bar(d, y, thick=2, x0=EDGE, x1=FAR, colour=None):
    """A horizontal rule, *thick* pixels tall, at height *y*."""
    d.rectangle([x0, y, x1, y + thick - 1], fill=colour or C["ink"])


# ---------------------------------------------------------------------------
# Typefaces, found lazily so a missing font falls back to the shipped image
# ---------------------------------------------------------------------------

SEARCH = (
    "/usr/share/fonts/truetype/dejavu",
    "/usr/share/fonts/truetype/liberation",
    "/usr/share/fonts/truetype/freefont",
)


def locate(candidates):
    for folder in SEARCH:
        for name in candidates:
            path = os.path.join(folder, name)
            if os.path.isfile(path):
                return path
    return None


class Faces:
    """One file per job on the page; looked up once per run."""

    def __init__(self, loader):
        self._load = loader
        self.headline = locate(("DejaVuSerif-Bold.ttf", "LiberationSerif-Bold.ttf"))
        self.standfirst = locate(("LiberationSerif-Bold.ttf", "DejaVuSerif-Bold.ttf"))
        self.text = locate(("LiberationSerif-Regular.ttf", "DejaVuSerif.ttf"))
        self.strong = locate(("DejaVuSans-Bold.ttf", "LiberationSans-Bold.ttf"))
        self.plain = locate(("DejaVuSans.ttf", "LiberationSans-Regular.ttf"))
        if not all([self.headline, self.standfirst, self.text,
                    self.strong, self.plain]):
            raise RuntimeError("no usable font found")

    def font(self, path, size):
        return self._load.truetype(path, size)


# ---------------------------------------------------------------------------
# Little pictures -- one per story, each drawn inside its own box with at
# least six pixels to spare on every side.
# ---------------------------------------------------------------------------


def glyph_riot(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(52, 38, 44))
    moon = (x + w - 66, y + 12, x + w - 18, y + 60)
    d.ellipse(moon, fill=(233, 196, 90))
    left_block = (x + 24, y + 78, x + 128, y + h - 30)
    right_block = (x + w - 140, y + 96, x + w - 24, y + h - 30)
    d.rectangle(left_block, fill=(30, 30, 36))
    d.rectangle(right_block, fill=(44, 40, 46))
    for wx in (x + 40, x + 72, x + 104):
        d.rectangle([wx, y + 96, wx + 16, y + 122], fill=(240, 214, 140))
    for fx, fy, fr in ((62, 66, 16), (86, 54, 19), (110, 68, 14)):
        d.ellipse([x + fx - fr, y + fy - fr, x + fx + fr, y + fy + fr],
                  fill=C["ember"])
    d.ellipse([x + 76, y + 58, x + 96, y + 78], fill=(240, 180, 60))
    for cx, cy, r in ((w - 196, 52, 13), (w - 170, 40, 15), (w - 144, 54, 11)):
        d.ellipse([x + cx - r, y + cy - r, x + cx + r, y + cy + r],
                  fill=C["smoke"])
    street = (x, y + h - 30, x + w, y + h)
    d.rectangle(street, fill=(24, 22, 26))
    for i in range(5):
        bx = x + 20 + i * ((w - 40) // 5)
        d.rectangle([bx, y + h - 22, bx + 18, y + h - 10], fill=(120, 112, 100))


def glyph_atom(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=C["navy"])
    cx, cy = x + w // 2, y + h // 2
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], outline=C["cream"], width=2)
    d.ellipse([cx - 34, cy - 12, cx + 34, cy + 12], outline=C["cream"], width=2)
    d.ellipse([cx - 12, cy - 34, cx + 12, cy + 34], outline=C["cream"], width=2)
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=C["gold"])
    d.ellipse([cx + 24, cy - 32, cx + 30, cy - 26], fill=(240, 214, 140))
    d.ellipse([cx - 36, cy + 8, cx - 30, cy + 14], fill=(240, 214, 140))
    d.ellipse([cx + 8, cy + 30, cx + 14, cy + 36], fill=(240, 214, 140))


def glyph_rupee(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=C["teal"])
    base = y + h - 12
    for i, bh in enumerate((14, 22, 30, 40)):
        bx = x + 18 + i * 26
        d.rectangle([bx, base - bh, bx + 18, base], fill=(240, 232, 214))
    d.line(
        [(x + 22, base - 18), (x + 52, base - 34), (x + 82, base - 44),
         (x + 112, base - 56)],
        fill=C["gold"],
        width=4,
        joint="curve",
    )
    head = [(x + 112, base - 56), (x + 100, base - 52), (x + 110, base - 44)]
    d.polygon(head, fill=C["gold"])


def glyph_peaks(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=C["sky"])
    d.ellipse([x + w - 52, y + 10, x + w - 20, y + 42], fill=(233, 196, 90))
    first = [(x + 12, y + h - 10), (x + 96, y + 18), (x + 180, y + h - 10)]
    d.polygon(first, fill=(120, 136, 155))
    cap1 = [(x + 96, y + 18), (x + 78, y + 36), (x + 114, y + 36)]
    d.polygon(cap1, fill=(240, 240, 235))
    second = [(x + 150, y + h - 10), (x + 216, y + 34), (x + w - 12, y + h - 10)]
    d.polygon(second, fill=(139, 155, 175))
    cap2 = [(x + 216, y + 34), (x + 202, y + 48), (x + 230, y + 48)]
    d.polygon(cap2, fill=(240, 240, 235))
    d.rectangle([x, y + h - 10, x + w, y + h], fill=(214, 196, 160))


def glyph_stage(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=C["wine"])
    left_curtain = [(x, y), (x + 44, y), (x + 20, y + h - 14), (x, y + h - 14)]
    right_curtain = [(x + w, y), (x + w - 44, y), (x + w - 20, y + h - 14),
                     (x + w, y + h - 14)]
    d.polygon(left_curtain, fill=(96, 18, 26))
    d.polygon(right_curtain, fill=(96, 18, 26))
    boards = (x + 52, y + 12, x + w - 52, y + h - 12)
    d.rectangle(boards, fill=(240, 232, 214))
    d.rectangle([x + 52, y + 12, x + w - 52, y + 18], fill=C["gold"])
    d.rectangle([x + 52, y + h - 18, x + w - 52, y + h - 12], fill=C["gold"])
    cone = [(x + w // 2 - 8, y + 12), (x + w // 2 + 8, y + 12),
            (x + w // 2 + 26, y + h - 18), (x + w // 2 - 26, y + h - 18)]
    d.polygon(cone, fill=(240, 214, 140))


def glyph_talks(d, box):
    x, y, w, h = box
    d.rectangle([x, y, x + w, y + h], fill=(232, 214, 178))
    d.ellipse([x + 14, y + 6, x + 118, y + 28], fill=(240, 240, 235))
    tail_a = [(x + 40, y + 26), (x + 52, y + 26), (x + 44, y + 36)]
    d.polygon(tail_a, fill=(240, 240, 235))
    d.ellipse([x + w - 118, y + 10, x + w - 14, y + 32], fill=C["navy"])
    tail_b = [(x + w - 52, y + 30), (x + w - 40, y + 30), (x + w - 48, y + 40)]
    d.polygon(tail_b, fill=C["navy"])
    d.rectangle([x + 12, y + h - 8, x + w - 12, y + h - 4], fill=C["ink"])


GLYPHS = {
    "riot": glyph_riot,
    "atom": glyph_atom,
    "rupee": glyph_rupee,
    "peaks": glyph_peaks,
    "stage": glyph_stage,
    "talks": glyph_talks,
}


# ---------------------------------------------------------------------------
# The page, top to bottom
# ---------------------------------------------------------------------------


def masthead(d, f):
    bar(d, 14, thick=4)
    meta = f.font(f.strong, 19)
    d.text((EDGE, 24), "No. 339", font=meta, fill=C["grey"], anchor="la")
    d.text((FAR, 24), "SIX STORIES", font=meta, fill=C["grey"], anchor="ra")
    mast = f.font(f.headline, 104)
    d.text((W // 2, 48), "THE WORLD", font=mast, fill=C["ink"], anchor="ma")
    bar(d, 162, thick=3)
    date = f.font(f.strong, 32)
    d.text((W // 2, 174), "SATURDAY  5  DECEMBER  2026", font=date,
           fill=C["red"], anchor="ma")
    sub = f.font(f.strong, 18)
    d.text((EDGE, 214), "THE DAY'S NEWS IN ONE IMAGE", font=sub,
           fill=C["ink"], anchor="la")
    d.text((FAR, 214), "WORLD  \u2022  POLITICS  \u2022  CLIMATE", font=sub,
           fill=C["ink"], anchor="ra")
    bar(d, 240, thick=3)


def lead(d, f):
    kicker, head, standfirst, body, caption, glyph = LEAD
    x, w = EDGE, 460
    tag = f.font(f.strong, 21)
    d.text((x, 254), kicker, font=tag, fill=C["red"], anchor="la")
    y = 284
    y = para(d, head, f.font(f.headline, 46), x, y, w, 52) + 8
    y = para(d, standfirst, f.font(f.standfirst, 21), x, y, w, 26) + 6
    para(d, body, f.font(f.text, 20), x, y, w, 25)
    ax, aw, ah = 512, FAR - 512, 194
    GLYPHS[glyph](d, (ax, 254, aw, ah))
    cap = f.font(f.plain, 15)
    d.text((ax, 456), caption, font=cap, fill=C["grey"], anchor="la")
    bar(d, TOP_RULE)


def story_row(d, f, y0, art_h, head_px, deck_px, stories, div_bottom):
    for i, (kicker, head, standfirst, glyph) in enumerate(stories):
        x = EDGE + i * STEP
        GLYPHS[glyph](d, (x, y0, COL, art_h))
        ky = y0 + art_h + 6
        tag = f.font(f.strong, 19)
        d.text((x, ky), kicker, font=tag, fill=C["red"], anchor="la")
        y = para(d, head, f.font(f.headline, head_px), x, ky + 24,
                 COL, head_px + 6) + 5
        para(d, standfirst, f.font(f.text, deck_px), x, y,
             COL, deck_px + 2)
        if i:
            vx = EDGE + i * STEP - GAP // 2 - 1
            d.line([vx, y0, vx, div_bottom], fill=C["pale"], width=1)


def briefs(d, f, x, y0, w, h):
    d.rectangle([x, y0, x + w, y0 + h], outline=C["ink"], width=2)
    inner = x + 12
    title = f.font(f.strong, 18)
    d.text((inner, y0 + 10), "ALSO TODAY", font=title, fill=C["red"],
           anchor="la")
    item_font = f.font(f.text, 17)
    y = y0 + 36
    for item in BRIEFS:
        for line in split_lines(d, item, item_font, w - 24):
            d.text((inner, y), line, font=item_font, fill=C["ink"], anchor="la")
            y += 21
        y += 6


def colophon(d, f):
    bar(d, BASE_RULE)
    small = f.font(f.plain, 12)
    for i, line in enumerate(COLOPHON):
        d.text((EDGE, BASE_RULE + 6 + i * 14), line, font=small,
               fill=C["grey"], anchor="la")


# ---------------------------------------------------------------------------
# Putting it together, and the way in and out
# ---------------------------------------------------------------------------


def render():
    """Draw the whole page; returns a Pillow image."""
    from PIL import Image, ImageDraw, ImageFont

    faces = Faces(ImageFont)
    img = Image.new("RGB", (W, H), C["paper"])
    d = ImageDraw.Draw(img)
    masthead(d, faces)
    lead(d, faces)
    story_row(d, faces, 520, 84, 26, 20, ROW_A, 772)
    bar(d, MID_RULE)
    story_row(d, faces, 798, 48, 27, 18, ROW_B, 984)
    briefs(d, faces, EDGE + 2 * STEP, 798, COL, 186)
    colophon(d, faces)
    # The new rate, set in a real face at the foot of the RBI picture,
    # clear of the bars and the arrow.
    rate_x = EDGE + STEP + COL - 8
    rate_y = 520 + 84 - 6
    rate = faces.font(faces.strong, 26)
    d.text((rate_x, rate_y), "6%", font=rate, fill=C["gold"], anchor="rs")
    return img


def fallback(out):
    """Copy the shipped frontpage.png when drawing is impossible."""
    base = os.path.dirname(os.path.abspath(__file__))
    shipped = os.path.join(base, "frontpage.png")
    if not os.path.isfile(shipped):
        raise SystemExit("cannot draw and no shipped frontpage.png to fall back to")
    shutil.copyfile(shipped, out)
    print("fallback: copied shipped frontpage.png to", out)


def build(out):
    try:
        page = render()
    except (ImportError, RuntimeError, OSError) as err:
        print("drawing unavailable (%s); using fallback" % err)
        fallback(out)
        return
    page.save(out, format="PNG")


def main(argv):
    target = argv[1] if len(argv) > 1 else "/output/entry.png"
    folder = os.path.dirname(os.path.abspath(target))
    if folder:
        os.makedirs(folder, exist_ok=True)
    build(target)
    data = open(target, "rb").read()
    print("wrote %s (%d bytes) sha256=%s"
          % (target, len(data), hashlib.sha256(data).hexdigest()))


if __name__ == "__main__":
    main(sys.argv)
