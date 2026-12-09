# -*- coding: utf-8 -*-
"""物理原卷 -> 页图 + OCR（仿 chem_build.py，路径换成 G 盘物理卷）

用法:
  python scripts/pastpaper/phys_build.py 2012          # 整册（试卷 + 评卷参考）
  python scripts/pastpaper/phys_build.py 2025 --only P1A P2 MS

产出:
  scratch/_phys_pages/<key>/p001.jpg ...   (200 dpi 页图，按合并后顺序编号)
  scratch/_phys_pages/<key>/ocr.json       [{page,W,H,blocks:[...]}]
  scratch/_phys_pages/<key>/pages.json     每页来源 {page, src, srcpage}
"""
import io
import json
import os
import sys
import time

import pymupdf
from rapidocr_onnxruntime import RapidOCR

SRC = (r"G:\.shortcut-targets-by-id\1j-j-2gxdrFRBPz-Pnuv31FRi8n_Fx_MA"
       r"\DSE Past Paper（持續更新中）\14. 物理")
_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(_ROOT, "scratch", "_phys_pages")
DPI = 200

# key -> [(标签, 相对路径)]
BOOKS = {
    "2012": [("ALL", "2012/2012.pdf")],
    "2013": [("ALL", "2013/2013.pdf")],
    "2014": [("ALL", "2014/2014.pdf")],
    "2015": [("ALL", "2015/2015.pdf")],
    "2016": [("ALL", "2016/2016.pdf")],
    "2017": [("ALL", "2017/2017.pdf")],
    "2018": [("ALL", "2018/2018.pdf")],
    "2019": [("ALL", "2019/2019.pdf")],
    "2020": [("ALL", "2020/2020.pdf")],
    "2021": [("ALL", "2021/2021.pdf")],
    "2022": [("ALL", "2022/2022.pdf")],
    "2023": [("ALL", "2023/2023.pdf")],
    "2024": [("ALL", "2024/2024.pdf")],
    "2025": [("ALL", "2025/2025.pdf")],
}
# 分卷版（内容更清晰时用）
BOOKS_PART = {
    "2023": [("P1", "2023/2023卷一.pdf"), ("P2", "2023/2023卷二.pdf")],
    "2024": [("P1", "2024/2024卷一.pdf"), ("P2", "2024/2024卷二.pdf"), ("SP1B", "2024/2024樣本卷1B.pdf")],
    "2025": [("P1A", "2025/2025 PHY P1A.pdf"), ("P1B", "2025/2025 PHY P1B.pdf"),
             ("P2", "2025/2025 PHY P2.pdf"), ("MS", "2025/2025 PHY MS.pdf"), ("CP", "2025/2025 PHY CP.pdf")],
}

_eng = None


def eng():
    global _eng
    if _eng is None:
        _eng = RapidOCR()
    return _eng


def build(parts, outdir):
    os.makedirs(outdir, exist_ok=True)
    from PIL import Image

    pages, meta = [], []
    n = 0
    t0 = time.time()
    for tag, pdf_rel in parts:
        pdf = os.path.join(SRC, pdf_rel.replace("/", os.sep))
        if not os.path.exists(pdf):
            print("  !! missing:", pdf)
            continue
        doc = pymupdf.open(pdf)
        for pi, page in enumerate(doc):
            n += 1
            jpg = os.path.join(outdir, "p%03d.jpg" % n)
            if not os.path.exists(jpg):
                pix = page.get_pixmap(dpi=DPI)
                if hasattr(pix, "pil_save"):
                    pix.pil_save(jpg, quality=92)
                else:
                    pix.save(jpg)
            with Image.open(jpg) as im:
                W, H = im.size
            res, _ = eng()(jpg)
            blocks = []
            for item in res or []:
                box, txt, score = item[0], item[1], item[2]
                xs = [p[0] for p in box]
                ys = [p[1] for p in box]
                blocks.append({
                    "x": int(min(xs)), "y": int(min(ys)),
                    "x2": int(max(xs)), "y2": int(max(ys)),
                    "txt": txt, "score": float(score),
                })
            blocks.sort(key=lambda b: (b["y"], b["x"]))
            pages.append({"page": n, "W": W, "H": H, "blocks": blocks})
            meta.append({"page": n, "src": tag, "srcpage": pi + 1})
            print("  p%03d [%s %d] %d blocks" % (n, tag, pi + 1, len(blocks)), flush=True)
        doc.close()
    with io.open(os.path.join(outdir, "ocr.json"), "w", encoding="utf-8") as f:
        json.dump(pages, f, ensure_ascii=False, indent=1)
    with io.open(os.path.join(outdir, "pages.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1)
    print("  done: %d pages, %.1fs" % (len(pages), time.time() - t0))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    keys = sys.argv[1:]
    part = "--part" in keys
    keys = [k for k in keys if not k.startswith("--")]
    for key in keys:
        book = BOOKS_PART if part else BOOKS
        if key not in book:
            print("unknown key:", key)
            continue
        print("== %s ==" % key)
        build(book[key], os.path.join(OUT, key + ("_part" if part else "")))


if __name__ == "__main__":
    main()
