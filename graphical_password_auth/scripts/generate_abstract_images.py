"""
Generate the two original abstract-pattern images used as sample
authentication images. They are created from code, so no licence applies.

Run from the project folder:  python scripts/generate_abstract_images.py
"""

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "sample_images"
W, H = 1200, 800


def geometric_mosaic(path):
    rnd = random.Random(42)
    img = Image.new("RGB", (W, H), "#0F172A")
    draw = ImageDraw.Draw(img)
    palette = ["#2563EB", "#38BDF8", "#F59E0B", "#16A34A", "#DC2626", "#A855F7", "#F8FAFC", "#64748B"]
    cell = 100
    for gx in range(0, W, cell):
        for gy in range(0, H, cell):
            colour = rnd.choice(palette)
            shape = rnd.randint(0, 3)
            if shape == 0:
                draw.rectangle([gx + 8, gy + 8, gx + cell - 8, gy + cell - 8], fill=colour)
            elif shape == 1:
                draw.ellipse([gx + 10, gy + 10, gx + cell - 10, gy + cell - 10], fill=colour)
            elif shape == 2:
                corner = rnd.randint(0, 3)
                pts = [(gx, gy), (gx + cell, gy), (gx + cell, gy + cell), (gx, gy + cell)]
                del pts[corner]
                draw.polygon(pts, fill=colour)
            else:
                draw.pieslice(
                    [gx - cell // 2, gy - cell // 2, gx + cell // 2 + cell // 2, gy + cell // 2 + cell // 2],
                    0,
                    90,
                    fill=colour,
                )
    img.save(path, quality=92)


def wave_rings(path):
    rnd = random.Random(7)
    base = Image.new("RGB", (W, H), "#F8FAFC")
    draw = ImageDraw.Draw(base)
    for i in range(0, H, 6):
        t = i / H
        colour = (int(37 + 180 * t), int(99 + 60 * (1 - t)), int(235 - 120 * t))
        offset = int(40 * math.sin(i / 45))
        draw.line([(0, i + offset), (W, i - offset)], fill=colour, width=4)
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for _ in range(14):
        cx, cy, r = rnd.randint(60, W - 60), rnd.randint(60, H - 60), rnd.randint(30, 120)
        colour = rnd.choice([(245, 158, 11), (22, 163, 74), (220, 38, 38), (15, 23, 42), (255, 255, 255)])
        for k in range(4):
            rr = r - k * (r // 4)
            od.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=colour + (230,), width=6)
    base = base.filter(ImageFilter.SMOOTH)
    base.paste(overlay, (0, 0), overlay)
    base.save(path, quality=92)


if __name__ == "__main__":
    geometric_mosaic(OUT / "geometric_mosaic.jpg")
    wave_rings(OUT / "wave_rings.jpg")
    print("Abstract images written to", OUT)
