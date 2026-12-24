# -*- coding: utf-8 -*-
"""检测页面上的插图候选框（非文字墨迹带）
输出 scratch/_bio2326/figs.json: {key: {page: [ {x0,y0,x1,y1,area} ] }}
"""
import json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PAGES = os.path.join(HERE, "pages")

def detect(key, page):
    if key == "2023A":
        d = os.path.join(os.path.dirname(HERE), "_pp_pages", "2023A")
        im = Image.open(os.path.join(d, "p%03d.jpg" % page)).convert("L")
        ocr = json.load(open(os.path.join(d, "ocr.json"), encoding="utf-8"))
    else:
        d = os.path.join(PAGES, key)
        im = Image.open(os.path.join(d, "p%03d.png" % page)).convert("L")
        ocr = json.load(open(os.path.join(d, "ocr.json"), encoding="utf-8"))
    W, H = im.size
    a = np.array(im)
    ink = a < 190
    pg = [p for p in ocr if p["page"] == page][0]
    tm = np.zeros_like(ink)
    for b in pg["blocks"]:
        x0 = max(0, b["x"] - 5); y0 = max(0, b["y"] - 5)
        x1 = min(W, b["x2"] + 5); y1 = min(H, b["y2"] + 5)
        tm[y0:y1, x0:x1] = True
    res = ink & ~tm
    rows = res.sum(axis=1).astype(float)
    rs = np.convolve(rows, np.ones(9) / 9, "same")
    thr = W * 0.008
    bands = []
    inb = False; y0 = 0
    for y in range(H):
        if rs[y] > thr and not inb:
            inb = True; y0 = y
        elif rs[y] <= thr and inb:
            inb = False
            bands.append((y0, y))
    if inb:
        bands.append((y0, H))
    # merge close bands
    merged = []
    for b in bands:
        if merged and b[0] - merged[-1][1] < 25:
            merged[-1] = (merged[-1][0], b[1])
        else:
            merged.append(b)
    out = []
    for y0, y1 in merged:
        if y1 - y0 < 30:
            continue
        sub = res[y0:y1]
        cols = sub.sum(axis=0)
        xs = np.where(cols > 0)[0]
        if len(xs) == 0:
            continue
        x0, x1 = int(xs[0]), int(xs[-1])
        area = int(sub[:, x0:x1 + 1].sum())
        out.append({"x0": x0, "y0": int(y0), "x1": x1, "y1": int(y1), "area": area, "h": int(y1 - y0), "w": int(x1 - x0)})
    return out

if __name__ == "__main__":
    keys = {"2023": ("2023A", [2,3,4,5,6,7,8,9,10,11]),
            "2024": ("2024P1A", [2,3,4,5,6,7,8,9,10,11]),
            "2025": ("2025P1A", list(range(2,16))),
            "2026": ("2026Full", list(range(5,19)))}
    res = {}
    for y, (key, pages) in keys.items():
        res[y] = {}
        for p in pages:
            res[y][p] = detect(key, p)
    json.dump(res, open(os.path.join(HERE, "figs.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for y in res:
        for p in res[y]:
            print(y, "p%d" % p, [(c["x0"], c["y0"], c["x1"], c["y1"], c["w"], c["h"]) for c in res[y][p]])
