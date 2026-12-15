#!/usr/bin/env python3
"""Draws the app icons into docs/icons. Needs Pillow:  pip install pillow"""
from pathlib import Path
from PIL import Image, ImageDraw

HERE = Path(__file__).parent
OUT = HERE / "docs" / "icons"
OUT.mkdir(parents=True, exist_ok=True)
BG, FG = (11, 79, 138), (255, 255, 255)
S = 1024  # draw large, then scale down for clean edges


def glyph(d, box):
    """Suitcase with a tick. box = (x0, y0, size) in pixels."""
    x0, y0, s = box
    P = lambda x, y: (x0 + x * s, y0 + y * s)
    # handle
    d.rounded_rectangle([*P(.36, .15), *P(.64, .36)], radius=.05 * s, outline=FG, width=int(.055 * s))
    # body
    d.rounded_rectangle([*P(.10, .29), *P(.90, .88)], radius=.09 * s, fill=FG)
    # tick
    pts = [P(.31, .59), P(.45, .73), P(.70, .45)]
    d.line(pts, fill=BG, width=int(.075 * s), joint="curve")
    for p in (pts[0], pts[-1]):
        r = .0375 * s
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=BG)


def make(size, kind):
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if kind == "any":
        d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(S * .22), fill=BG)
        c = S * .72
    else:  # maskable and apple-touch: full bleed, content inside the safe zone
        d.rectangle([0, 0, S, S], fill=BG)
        c = S * (.60 if kind == "maskable" else .74)
    glyph(d, ((S - c) / 2, (S - c) / 2, c))
    if kind != "any":
        img = img.convert("RGB")
    return img.resize((size, size), Image.LANCZOS)


make(192, "any").save(OUT / "icon-192.png")
make(512, "any").save(OUT / "icon-512.png")
make(512, "maskable").save(OUT / "icon-maskable-512.png")
make(180, "apple").save(OUT / "apple-touch-icon.png")
make(32, "any").save(OUT / "favicon-32.png")
print("icons written to", OUT)
