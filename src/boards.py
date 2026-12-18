"""Design boards for the symbol options and the end-card tagline mock-ups.

Outputs (in ../symbols/):
  options.png              the three symbol options side by side
  symbol_A.svg / _B / _C   vector source of each option
  endcard_taglines.png     the three tagline candidates on a 9:16 end card
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import symbols  # noqa: E402
from draw import Canvas, stroke, glow  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "symbols")
FONT_DIR = os.path.join(ROOT, "assets", "fonts")
BG = np.array([11, 11, 13], np.float32)
INK = np.array([246, 243, 236], np.float32)


def polyline_dist(cv, pts):
    """Distance from every pixel to a polyline, evaluated only inside its bounding box."""
    d = np.full((cv.h, cv.w), 1e9, np.float32)
    for a, b in zip(pts[:-1], pts[1:]):
        d = np.minimum(d, cv.seg_dist(a, b))
    return d


def symbol_distance(cv, sym, ring=True):
    d = cv.arc_dist((0, 0), 1.0, 0, 2 * np.pi) if ring else np.full((cv.h, cv.w), 1e9, np.float32)
    for st in sym["strokes"]:
        # resample to keep the number of segments small for straight strokes
        if len(st) > 2 and np.allclose(np.diff(st, 2, axis=0), 0, atol=1e-9):
            st = st[[0, -1]]
        elif len(st) > 90:
            st = st[np.linspace(0, len(st) - 1, 90).astype(int)]
        d = np.minimum(d, polyline_dist(cv, st))
    return d


def render_mark(name, size=900, width_frac=0.024, ring=True):
    cv = Canvas(size, size, size / 2, size / 2, size * 0.40)
    d = symbol_distance(cv, symbols.get(name), ring)
    a = stroke(d, width_frac * cv.R, cv.px)[..., None]
    img = BG * (1 - a) + INK * a
    return Image.fromarray(img.clip(0, 255).astype(np.uint8))


def render_endcard(name, text, W=1080, H=1920, font_file="CormorantGaramond-SemiBold.ttf"):
    R = 0.20 * W
    cx, cy = W / 2, 0.44 * H
    cv = Canvas(W, H, cx, cy, R)
    d = symbol_distance(cv, symbols.get(name))
    core = stroke(d, 0.022 * R, cv.px)
    bloom = 0.55 * glow(d, 5, cv.px) + 0.22 * glow(d, 18, cv.px) + 0.08 * glow(d, 60, cv.px)
    J = symbols.get(name)["junction"]
    hub = np.exp(-((cv.X - J[0]) ** 2 + (cv.Y - J[1]) ** 2) / (2 * 0.16 ** 2)) * 0.10
    # soft vignette background
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    vig = 1 - 0.55 * (((xx - cx) / W) ** 2 + ((yy - cy) / H) ** 2) * 2.2
    bg = np.array([7, 7, 9], np.float32) * vig[..., None]
    cool = np.array([200, 214, 255], np.float32)
    img = bg + (bloom + hub)[..., None] * cool * 0.55
    a = core[..., None]
    img = img * (1 - a) + INK * a
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    # tagline: small caps feel, wide tracking
    dr = ImageDraw.Draw(im)
    font = ImageFont.truetype(os.path.join(FONT_DIR, font_file), int(0.034 * W))
    track = 0.30 * font.size
    widths = [dr.textlength(ch, font=font) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = (W - total) / 2
    y = cy + R + 0.95 * R
    for ch, w in zip(text, widths):
        dr.text((x, y), ch, font=font, fill=(226, 224, 220))
        x += w + track
    return im


def write_svg(name, path, size=1000):
    sym = symbols.get(name)
    R = size * 0.40
    c = size / 2
    sw = 0.024 * R

    def P(p):
        return f"{c + p[0] * R:.2f},{c - p[1] * R:.2f}"

    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}">',
             f'<rect width="100%" height="100%" fill="#0b0b0d"/>',
             f'<g fill="none" stroke="#f6f3ec" stroke-width="{sw:.2f}" stroke-linecap="round" stroke-linejoin="round">',
             f'<circle cx="{c}" cy="{c}" r="{R:.2f}"/>']
    for st in sym["strokes"]:
        if len(st) > 90:
            st = st[np.linspace(0, len(st) - 1, 90).astype(int)]
        parts.append('<polyline points="' + " ".join(P(p) for p in st) + '"/>')
    parts.append("</g></svg>")
    with open(path, "w") as f:
        f.write("\n".join(parts))


def main():
    os.makedirs(OUT, exist_ok=True)
    labels = {"A": "A", "B": "B", "C": "C"}
    marks = [render_mark(n) for n in "ABC"]
    S = marks[0].width
    sheet = Image.new("RGB", (3 * S + 40, S + 90), tuple(BG.astype(int)))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.truetype(os.path.join(FONT_DIR, "Cinzel-Regular.ttf"), 54)
    for i, (n, m) in enumerate(zip("ABC", marks)):
        x = 10 + i * (S + 10)
        sheet.paste(m, (x, 80))
        dr.text((x + S / 2, 40), labels[n], font=font, fill=(205, 200, 190), anchor="mm")
    sheet.save(os.path.join(OUT, "options.png"))
    for n in "ABC":
        write_svg(n, os.path.join(OUT, f"symbol_{n}.svg"))

    from config import TAGLINE  # noqa: F401  (the end card uses the candidates below)
    cands = ["YARA OR NOTHING", "YARA, BY NATURE", "YARA, EVERYWHERE"]
    cards = [render_endcard("A", t) for t in cands]
    w, h = cards[0].size
    sc = 0.5
    cw, ch = int(w * sc), int(h * sc)
    strip = Image.new("RGB", (3 * cw + 40, ch + 20), (30, 30, 32))
    for i, c in enumerate(cards):
        strip.paste(c.resize((cw, ch), Image.LANCZOS), (10 + i * (cw + 10), 10))
    strip.save(os.path.join(OUT, "endcard_taglines.png"))
    print("boards written to", OUT)


if __name__ == "__main__":
    main()
