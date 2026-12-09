# -*- coding: utf-8 -*-
"""物理卷一乙部（結構式題目）逐題裁頁圖。

物理乙部每題通常佔 1–3 頁、含 (a)(b)(i)(ii) 多級小題與大量圖表，
逐題拼成長圖在手機上很痛苦，所以照生物／化學的做法：**一題一組頁圖**。

輸出：
  site/img/lq/phys/<年>/qNNp<k>.webp      第 NN 題的第 k 頁
  scratch/physpp/lq_p1_<年>.json          {year, qnum, imgs[], pages[], marks}

用法：
  python scripts/pastpaper/phys_lq_build.py 2012
  python scripts/pastpaper/phys_lq_build.py            # 全部年份
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "scratch", "_phys_pages")
OUT = os.path.join(ROOT, "site", "img", "lq", "phys")
WORK2 = os.path.join(ROOT, "scratch", "physpp")

TARGET_W = 1000
WEBP_Q = 72
RE_Q = re.compile(r"^[\*＊]?\s*(\d{1,2})\s*[.．](?!\d)")
RE_MARK = re.compile(r"[\(（]\s*(\d{1,2})\s*分\s*[\)）]?")


def find_pages(ocrs, year):
    """卷一乙部頁範圍：乙部封面 → 卷二封面（或評卷參考）前。"""
    pages = sorted(ocrs)
    start = None
    for pg in pages:
        t = " ".join(b["txt"] for b in ocrs[pg]["blocks"])
        if pg > 10 and ("卷一乙部" in t or re.search(r"乙部\s*[:：]\s*全部", t)):
            start = pg
            break
    if start is None:
        return None
    end = max(pages)
    for pg in pages:
        if pg <= start:
            continue
        t = " ".join(b["txt"] for b in ocrs[pg]["blocks"])
        if "甲部：天文" in t or any(b["txt"].strip() in ("卷二", "卷二 ") for b in ocrs[pg]["blocks"][:6]):
            end = pg - 1
            break
    return start, end


def body_range(ocr):
    """去掉頁眉頁腳，回傳 (y0, y1)。"""
    bl = sorted(ocr["blocks"], key=lambda b: b["y"])
    H = ocr["H"]
    y0 = 0
    for b in bl:
        t = b["txt"].strip()
        if b["y"] < H * 0.08 and re.search(r"DSE|PHY|電腦條碼|請在此貼|^\\d{1,3}$", t):
            continue
        y0 = b["y"]
        break
    y1 = max([b["y2"] for b in bl])
    for b in sorted(bl, key=lambda b: -b["y"]):
        t = b["txt"].strip()
        if b["y"] > H * 0.90 and re.search(r"DSE|PHY|^\\d{1,3}$|續\\s*後\\s*頁|邊界以外", t):
            y1 = b["y"]
            continue
        break
    return max(0, y0 - 10), min(H, y1 + 10)


RE_FOOT = re.compile(r"邊界以外|DSE|PHY|^\d{1,3}$")
RE_HEAD = re.compile(r"DSE|PHY|條碼|請在此貼|^\d{1,3}$")


def crop_page(year, pg, ocr):
    """裁掉四周雜物：頁眉條碼框、頁腳卷名／頁碼、「寫於邊界以外的答案」直排提示。

    這些東西各年位置不一（2012 的頁腳在 87% 高、2020 在 90%），用固定比例會漏，
    所以按 OCR 文字塊判定；直排提示的特徵是「寬 < 70px、高 > 150px」。
    """
    im = Image.open(os.path.join(WORK, year, "p%03d.jpg" % pg)).convert("RGB")
    H, W = im.height, im.width
    bl = ocr["blocks"]
    y0, y1 = int(H * 0.030), int(H * 0.940)
    head = [b for b in bl if b["y"] < H * 0.09 and RE_HEAD.search(b["txt"].strip())]
    if head:
        y0 = min(H, max(b["y2"] for b in head) + 8)
    foot = [b for b in bl if b["y"] > H * 0.85 and RE_FOOT.search(b["txt"].strip())]
    if foot:
        y1 = max(y0 + 100, min(b["y"] for b in foot) - 12)
    body = [b for b in bl if not ((b["x2"] - b["x"]) < 70 and (b["y2"] - b["y"]) > 150)]
    x0 = int(W * 0.050)
    x1 = int(W * 0.950)
    if body:
        x0 = max(0, min(b["x"] for b in body) - 18)
        x1 = min(W, max(b["x2"] for b in body) + 18)
    piece = im.crop((x0, y0, x1, y1))
    if piece.width > TARGET_W:
        r = TARGET_W / piece.width
        piece = piece.resize((TARGET_W, int(piece.height * r)), Image.LANCZOS)
    return piece


def build(year):
    ocrs = {d["page"]: d for d in json.load(open(os.path.join(WORK, year, "ocr.json"),
                                                  encoding="utf-8"))}
    cfgp = os.path.join(WORK2, "config.json")
    cfg = json.load(open(cfgp, encoding="utf-8")) if os.path.exists(cfgp) else {}
    manual = (cfg.get(year) or {}).get("lq_p1_pages")
    rng = tuple(manual) if manual else find_pages(ocrs, year)
    if not rng:
        print("!! %s 找不到乙部" % year)
        return []
    start, end = rng
    print("%s 乙部 p%d–p%d" % (year, start, end))
    # 題號：左側、且在本部範圍內
    got = {}
    for pg in range(start, end + 1):
        for b in ocrs[pg]["blocks"]:
            t = b["txt"].strip()
            m = RE_Q.match(t)
            if not m or b["x"] > ocrs[pg]["W"] * 0.30:
                continue
            n = int(m.group(1))
            if 1 <= n <= 14 and n not in got:
                got[n] = (pg, b["y"])
    # 條帶補漏：題號被題幹糊住時整頁 OCR 會漏，左側窄條單獨認更穩
    from rapidocr_onnxruntime import RapidOCR
    global _ENG
    try:
        _ENG
    except NameError:
        _ENG = RapidOCR()
    missing = [n for n in range(1, max(got) if got else 1) if n not in got]
    for n in list(missing):
        prevs = [k for k in got if k < n]
        nexts = [k for k in got if k > n]
        lo = got[max(prevs)][0] if prevs else start
        hi = got[min(nexts)][0] if nexts else end
        for pg in range(lo, hi + 1):
            if pg not in ocrs or n in got:
                continue
            im = Image.open(os.path.join(WORK, year, "p%03d.jpg" % pg)).convert("RGB")
            crop = im.crop((int(im.width * 0.07), 0, int(im.width * 0.22), im.height))
            res, _ = _ENG(np.array(crop))
            for box, txt, sc in (res or []):
                m = re.match(r"^[\*＊]?\s*(\d{1,2})\s*[.．]\s*$", txt.strip())
                if m and int(m.group(1)) == n:
                    got[n] = (pg, int(min(p[1] for p in box)))
                    break

    if 1 not in got:
        # 第 1 題的題號常被掃描糊掉（2013 p24、2016 p20 都是），
        # 退而用「乙部標題之後第一個正文塊」當第 1 題起點。
        first = None
        for b in sorted(ocrs[start]["blocks"], key=lambda b: b["y"]):
            t = b["txt"].strip()
            if b["y"] < ocrs[start]["H"] * 0.09:
                continue
            if "乙部" in t or "全部試題" in t:
                continue
            first = b["y"]
            break
        if first is None:
            print("  !! 找不到第 1 題")
            return []
        got[1] = (start, first)
        print("  （第 1 題改用乙部首頁第一個正文塊 y=%d）" % first)

    os.makedirs(os.path.join(OUT, year), exist_ok=True)
    recs = []
    for n in sorted(got):
        pg0 = got[n][0]
        nxt = [k for k in sorted(got) if k > n]
        pg1 = got[nxt[0]][0] if nxt else end
        imgs, pages = [], []
        for pg in range(pg0, pg1 + 1):
            if pg not in ocrs:
                continue
            ocr = ocrs[pg]
            if ocr["W"] < 3000:          # 一般解像度
                pass
            if pg == pg0:
                ocr2 = dict(ocr)
                ocr2["blocks"] = [b for b in ocr["blocks"] if b["y"] >= got[n][1] - 10]
                im = crop_page(year, pg, ocr2)
            elif pg == pg1 and nxt:
                ycut = got[nxt[0]][1]
                ocr2 = dict(ocr)
                ocr2["blocks"] = [b for b in ocr["blocks"] if b["y2"] <= ycut]
                im = crop_page(year, pg, ocr2) if ocr2["blocks"] else None
                if im is None:
                    continue
            else:
                im = crop_page(year, pg, ocr)
            if im.height < 120:
                continue
            fn = "q%02dp%d.webp" % (n, len(imgs) + 1)
            im.save(os.path.join(OUT, year, fn), "WEBP", quality=WEBP_Q, method=5)
            imgs.append("img/lq/phys/%s/%s" % (year, fn))
            pages.append(pg)
        # 分值：範圍內所有「(N 分)」之和
        marks = 0
        text = []
        for pg in range(pg0, pg1 + 1):
            if pg not in ocrs:
                continue
            lim = got[nxt[0]][1] if (nxt and pg == pg1) else 10 ** 9
            for b in ocrs[pg]["blocks"]:
                if pg == pg0 and b["y"] < got[n][1] - 10:
                    continue
                if b["y"] > lim:
                    continue
                text.append(b["txt"])
                for mm in RE_MARK.findall(b["txt"]):
                    marks += int(mm)
        recs.append({"year": year, "paper": 1, "qnum": n, "imgs": imgs, "pages": pages,
                     "marks": marks, "stem": " ".join(text)[:900]})
    print("  題數 %d、頁圖 %d 張、分值合計 %d" %
          (len(recs), sum(len(r["imgs"]) for r in recs), sum(r["marks"] for r in recs)))
    os.makedirs(WORK2, exist_ok=True)
    json.dump(recs, open(os.path.join(WORK2, "lq_p1_%s.json" % year), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return recs


def main():
    years = sys.argv[1:] or ["2012", "2013", "2014", "2015", "2016", "2017", "2018",
                             "2019", "2020", "2021", "2022", "2023", "2024", "2025"]
    for y in years:
        build(y)


if __name__ == "__main__":
    main()
