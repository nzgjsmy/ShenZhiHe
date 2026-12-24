# -*- coding: utf-8 -*-
"""2023-2026 生物真题：PDF -> 页图(200dpi) + OCR
用法: python scratch/_bio2326/ocr_all.py key1 key2 ...
"""
import json, os, sys, time
import pymupdf
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "scratch", "_bio2326", "pages")

FILES = {
    "2023MS": r"D:/past paper/9. 生物/2023/2023 MS.pdf",
    "2023CP": r"D:/past paper/9. 生物/2023/2023 CP.pdf",
    "2023P2": r"D:/past paper/9. 生物/2023/2023 P2.pdf",
    "2024P1A": r"D:/past paper/9. 生物/2024/2024 P1A.pdf",
    "2024P1B": r"D:/past paper/9. 生物/2024/2024 P1B.pdf",
    "2024P2": r"D:/past paper/9. 生物/2024/2024 P2.pdf",
    "2024MSCP": r"D:/past paper/9. 生物/2024/2024 MS+CP.pdf",
    "2025P1A": r"D:/past paper/9. 生物/2025/2025 P1A.pdf",
    "2025P1B": r"D:/past paper/9. 生物/2025/2025 P1B.pdf",
    "2025P2": r"D:/past paper/9. 生物/2025/2025 P2.pdf",
    "2025MS": r"D:/past paper/9. 生物/2025/2025 MS.pdf",
    "2025CP": r"D:/past paper/9. 生物/2025/2025 CP.pdf",
    "2026Full": r"D:/past paper/9. 生物/2026/2026 Full.pdf",
}

_eng = None
def eng():
    global _eng
    if _eng is None:
        _eng = RapidOCR()
    return _eng

def run(key):
    pdf = FILES[key]
    outdir = os.path.join(OUT, key)
    os.makedirs(outdir, exist_ok=True)
    doc = pymupdf.open(pdf)
    pages = []
    t0 = time.time()
    for i, page in enumerate(doc):
        png = os.path.join(outdir, "p%03d.png" % (i + 1))
        if not os.path.exists(png):
            pix = page.get_pixmap(dpi=200)
            pix.save(png)
        with Image.open(png) as im:
            W, H = im.size
        res, _ = eng()(png)
        blocks = []
        for item in res or []:
            box, txt = item[0], item[1]
            xs = [p[0] for p in box]; ys = [p[1] for p in box]
            blocks.append({"x": int(min(xs)), "y": int(min(ys)),
                           "x2": int(max(xs)), "y2": int(max(ys)), "txt": txt})
        blocks.sort(key=lambda b: (b["y"], b["x"]))
        pages.append({"page": i + 1, "W": W, "H": H, "blocks": blocks})
        print("  %s p%02d %d blocks %.1fs" % (key, i + 1, len(blocks), time.time() - t0), flush=True)
    with open(os.path.join(outdir, "ocr.json"), "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False)
    print("[done]", key, len(pages), "%.0fs" % (time.time() - t0), flush=True)

if __name__ == "__main__":
    for k in sys.argv[1:]:
        if os.path.exists(os.path.join(OUT, k, "ocr.json")):
            print("[skip]", k); continue
        run(k)
