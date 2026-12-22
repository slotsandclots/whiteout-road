"""Puts pictures on one sheet with their names. A picture that is missing or black is named, never shown as a black field.

  python3 tools/check/sheet.py out.jpg folder_or_pictures... [--columns 4] [--width 640]
"""
import argparse, glob, os
from PIL import Image, ImageDraw, ImageStat

ap = argparse.ArgumentParser()
ap.add_argument("out"); ap.add_argument("pictures", nargs="+")
ap.add_argument("--columns", type=int, default=4); ap.add_argument("--width", type=int, default=640)
a = ap.parse_args()
paths = [q for p in a.pictures for q in (sorted(glob.glob(os.path.join(p, "*.jpg")) + glob.glob(os.path.join(p, "*.png"))) if os.path.isdir(p) else [p])]
cells, bad = [], []
for p in paths:
    name, note, im = os.path.splitext(os.path.basename(p))[0], "", None
    if not os.path.exists(p): note = "MISSING"
    else:
        im = Image.open(p).convert("RGB"); im = im.resize((a.width, round(im.height * a.width / im.width)))
        if max(ImageStat.Stat(im.convert("L")).extrema[0]) < 24: note = "BLACK"
    if note: bad.append(f"{name}: {note}")
    cells.append((name, note, im))
high = max((im.height for _, _, im in cells if im), default=a.width * 9 // 16) + 18
sheet = Image.new("RGB", (a.columns * a.width, -(-len(cells) // a.columns) * high), (70, 70, 70)); d = ImageDraw.Draw(sheet)
for i, (name, note, im) in enumerate(cells):
    x, y = i % a.columns * a.width, i // a.columns * high
    if im and not note: sheet.paste(im, (x, y + 18))
    d.text((x + 4, y + 3), f"{name} {note}", fill=(255, 90, 90) if note else (255, 255, 255))
sheet.save(a.out, quality=88)
print(f"{len(cells)} pictures, {len(bad)} missing or black"); print("\n".join(bad))
