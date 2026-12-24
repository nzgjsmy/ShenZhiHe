# -*- coding: utf-8 -*-
"""把 figs.json 的候选框裁成缩略图并拼成 contact sheet，用于人工挑选/命名"""
import json, os
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
FIGS = json.load(open(os.path.join(HERE, "figs.json"), encoding="utf-8"))
OUT = os.path.join(HERE, "sheets")
os.makedirs(OUT, exist_ok=True)


def page_img(year, p):
    if year == "2023":
        return Image.open(os.path.join(os.path.dirname(HERE), "_pp_pages", "2023A", "p%03d.jpg" % p))
    key = {"2024": "2024P1A", "2025": "2025P1A", "2026": "2026Full"}[year]
    return Image.open(os.path.join(HERE, "pages", key, "p%03d.png" % p))


def make_sheet(year):
    items = []
    for p, cands in FIGS[year].items():
        p = int(p)
        im = page_img(year, p)
        for i, c in enumerate(cands):
            crop = im.crop((max(0, c["x0"] - 8), max(0, c["y0"] - 8), min(im.width, c["x1"] + 8), min(im.height, c["y1"] + 8)))
            items.append((f"{year} p{p} #{i} y{c['y0']}", crop))
    # layout: max width 1600, cell height 260
    W = 1500
    cells = []
    for label, crop in items:
        sc = min(1.0, 700 / crop.width, 230 / crop.height)
        c2 = crop.resize((max(1, int(crop.width * sc)), max(1, int(crop.height * sc))))
        cells.append((label, c2))
    x = 5; y = 5; rowh = 0; pos = []
    for label, c in cells:
        if x + c.width + 10 > W:
            x = 5; y += rowh + 22; rowh = 0
        pos.append((x, y, label, c))
        x += c.width + 14
        rowh = max(rowh, c.height)
    H = y + rowh + 30
    sheet = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(sheet)
    for x, y, label, c in pos:
        sheet.paste(c, (x, y + 14))
        d.rectangle([x, y, x + c.width, y + c.height + 14], outline=(200, 200, 200))
        d.text((x + 2, y), label, fill=(200, 0, 0))
    out = os.path.join(OUT, "sheet_%s.png" % year)
    sheet.save(out)
    print(out, sheet.size, len(items))


for y in FIGS:
    make_sheet(y)
