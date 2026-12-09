# -*- coding: utf-8 -*-
"""物理 DSE 選擇題逐題裁圖（卷一甲部 + 卷二各部 MC）。

物理卷與數學一樣是掃描件、公式與圖形密集，走「原卷題圖」路線：
OCR 找題號 → 相鄰題號之間整幅裁下 → 跨頁自動拼接 → webp。

題號形態：
  卷一甲部：1.–36.（可能有 * 前綴＝延展題）
  卷二各部：1.1–1.8、2.1–2.8 …（部號.題號）

輸出：
  site/img/pp/phys/<year>/qNN.webp           卷一 MC（NN = 01–36）
  site/img/pp/phys/<year>/p2_<part>_qN.webp  卷二 MC（part = Q1..Q4）
  scratch/physpp/crops_<year>.json

用法：
    python scripts/pastpaper/phys_mc_build.py 2012 --sheet
    python scripts/pastpaper/phys_mc_build.py            # 全部年份
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "scratch", "_phys_pages")
OUTDIR = os.path.join(ROOT, "site", "img", "pp", "phys")
CROPDIR = os.path.join(ROOT, "scratch", "physpp")

TARGET_W = 1200        # 輸出寬度（各年掃描解像度差 4 倍，不能固定倍率）
WEBP_Q = 78
RE_NUM = re.compile(r"^[\*＊]?\s*(\d{1,2})\s*[.．](?!\d)\s*")
RE_P2 = re.compile(r"^[\*＊]?\s*(\d)\s*[.．]\s*(\d)\s*")   # 1.3 / 2.7


def load_ocr(year):
    p = os.path.join(WORK, year, "ocr.json")
    return {d["page"]: d for d in json.load(open(p, encoding="utf-8"))}


def page_rows(ocr, h, w):
    """把文字塊按行聚類，給出每行的 y 範圍與行首 x。"""
    rows = []
    for b in ocr["blocks"]:
        placed = False
        for r in rows:
            if abs(b["y"] - r["y0"]) < 18:
                r["y0"] = min(r["y0"], b["y"])
                r["y1"] = max(r["y1"], b["y2"])
                r["x0"] = min(r["x0"], b["x"])
                r["x1"] = max(r["x1"], b["x2"])
                placed = True
                break
        if not placed:
            rows.append({"y0": b["y"], "y1": b["y2"], "x0": b["x"], "x1": b["x2"]})
    rows.sort(key=lambda r: r["y0"])
    return rows


HEAD_RE = re.compile(r"(DSE|PHY|HKDSE|^\d{1,3}$)")


def body_top(ocr, h):
    """正文起點：只跳過真正的頁眉（卷名／頁碼），不要把頁頂的選項圖裁掉。
    2012 Q3 的 C／D 選項圖正好在下一頁頂部，舊寫法用「y>10%H」一刀切，整塊圖被丟掉。"""
    bl = sorted(ocr["blocks"], key=lambda b: b["y"])
    for b in bl:
        if b["y"] > h * 0.06 and HEAD_RE.search(b["txt"].strip()):
            continue
        if b["y2"] - b["y"] > 8:      # 跳過細線／噪點
            return b["y"]
    return 0


FOOT_RE = re.compile(r"(DSE|PHY|HKDSE|^\d{1,3}$|-\s*\d+\s*$)")


def body_bottom(year, pg, ocr):
    """正文底緣：用墨跡找，不能只看文字塊 —— 選項圖沒有文字塊，
    只取文字塊的 y2 會把頁底的 C／D 選項圖整塊切掉（2012 Q3 就是這樣丟的）。
    頁腳（卷名／頁碼）另按文字塊識別後排除。"""
    h = ocr["H"]
    foot = [b["y"] for b in ocr["blocks"]
            if b["y"] > h * 0.90 and FOOT_RE.search(b["txt"].strip())]
    lim = (min(foot) - 10) if foot else int(h * 0.985)
    im = Image.open(os.path.join(WORK, year, "p%03d.jpg" % pg)).convert("L")
    a = np.array(im)
    m = a < 170
    cf = m.mean(axis=0)
    m[:, cf > 0.55] = False
    rows = np.where(m[:lim].any(axis=1))[0]
    return int(rows.max()) if len(rows) else lim


def detect_q(ocrs, pages, part=None):
    """在指定頁集合裡找題號 → {n: (page, y)}。part 給定時只認「部.題」形態。"""
    got = {}
    for pg in pages:
        o = ocrs.get(pg)
        if not o:
            continue
        W, H = o["W"], o["H"]
        for b in o["blocks"]:
            t = b["txt"].strip()
            if part is not None:
                m = RE_P2.match(t)
                if not m or int(m.group(1)) != part or b["x"] > W * 0.35:
                    continue
                n = int(m.group(2))
            else:
                m = RE_NUM.match(t)
                if not m or b["x"] > W * 0.30:
                    continue
                n = int(m.group(1))
            got.setdefault(n, (pg, b["y"]))
    return got


def band_qnums(year, pg, W=None, x0=None, x1=None):
    """左側窄條補漏：題號常被 OCR 併進題幹，窄條單獨認更穩。"""
    from rapidocr_onnxruntime import RapidOCR
    global _ENG
    try:
        _ENG
    except NameError:
        _ENG = RapidOCR()
    p = os.path.join(WORK, year, "p%03d.jpg" % pg)
    im = Image.open(p).convert("RGB")
    if x0 is None:
        # 各年掃描解像度差 4 倍（2020 是 6445×9167），條帶要用頁寬比例，不能用固定像素
        x0, x1 = int(im.width * 0.10), int(im.width * 0.22)
    crop = im.crop((x0, 0, x1, im.height))
    arr = np.array(crop)
    res, _ = _ENG(arr)
    out = {}
    for box, txt, score in (res or []):
        t = txt.strip()
        m = re.match(r"^[\*＊]?\s*(\d{1,2})\s*[.．]\s*$", t)
        if m:
            out.setdefault(int(m.group(1)), (pg, int(min(p[1] for p in box))))
    return out


def fill_missing(year, got, page_list, expect, part=None):
    """按小範圍條帶補漏：對每個缺號，在預期頁附近找。"""
    missing = [n for n in expect if n not in got]
    if not missing:
        return []
    todo = []
    # 只對缺號附近 ±1 頁做條帶 OCR，避免全卷重跑
    for n in missing:
        near = sorted(got.items(), key=lambda kv: kv[1])
        prev = [(k, v) for k, v in near if k < n]
        nxt = [(k, v) for k, v in near if k > n]
        lo = prev[-1][1][0] if prev else page_list[0]
        hi = nxt[0][1][0] if nxt else page_list[-1]
        for pg in range(lo, hi + 1):
            if pg in page_list:
                todo.append((n, pg))
    fixed = []
    cache = {}
    for n, pg in todo:
        if pg not in cache:
            cache[pg] = band_qnums(year, pg)
        b = cache[pg]
        if n in b and n not in got:
            got[n] = b[n]
            fixed.append(n)
    return sorted(set(fixed))



def ink_x(im, ocr):
    """橫向範圍：以文字塊為準，剔掉右緣豎排提示（「寫於邊界以外的答案不予評閱」），
    那行字寬僅 40–60 px、高逾 300 px，跟著裁會把整條右黑邊帶進來。"""
    W = ocr["W"]
    bl = [b for b in ocr["blocks"]
          if b["x2"] < W * 0.93
          and not ((b["x2"] - b["x"]) < 90 and (b["y2"] - b["y"]) > 150 and b["x"] > W * 0.75)]
    if not bl:
        return 110, int(W * 0.94)
    x0 = max(0, min(int(W * 0.06), min(b["x"] for b in bl) - 30))
    x1 = min(im.width, max(b["x2"] for b in bl) + 26)
    return x0, x1


def text_of(ocrs, pg, y, nextpg, nexty, bottom):
    """題目區域的文字（給自動分類與題解草稿用）。"""
    out = []
    for b in ocrs[pg]["blocks"]:
        if b["y"] > y - 4 and (nextpg != pg or b["y"] < nexty):
            out.append(b["txt"])
    if nextpg != pg and nextpg in ocrs:
        for b in ocrs[nextpg]["blocks"]:
            if b["y"] < nexty:
                out.append(b["txt"])
    return "\n".join(out)[:1200]


def crop_one(year, ocrs, pg, y, nextpg, nexty, bottom, top):
    """裁 [pg,y] → [nextpg,nexty]；跨頁則垂直拼接。"""
    im1 = Image.open(os.path.join(WORK, year, "p%03d.jpg" % pg)).convert("RGB")
    o = ocrs[pg]
    x0, x1 = ink_x(im1, o)
    y0 = max(0, y - 12)
    if nextpg == pg:
        y1 = min(nexty, bottom) if nexty < 10 ** 6 else bottom
        y1 = max(y0 + 60, y1 - 6)
        piece = im1.crop((x0, y0, x1, y1))
    else:
        seg1 = im1.crop((x0, y0, x1, min(im1.height, bottom + 10)))
        im2 = Image.open(os.path.join(WORK, year, "p%03d.jpg" % nextpg)).convert("RGB")
        y2 = min(nexty, body_bottom(year, nextpg, ocrs[nextpg]))
        if y2 <= top + 40:          # 下一題緊貼頁頂，本頁內容已完整
            piece = seg1
        else:
            seg2 = im2.crop((x0, max(0, top - 6), x1, y2 - 6))
            w = max(seg1.width, seg2.width)
            piece = Image.new("RGB", (w, seg1.height + seg2.height + 8), "white")
            piece.paste(seg1, (0, 0))
            piece.paste(seg2, (0, seg1.height + 8))
    if piece.width > TARGET_W:
        r = TARGET_W / piece.width
        piece = piece.resize((TARGET_W, int(piece.height * r)), Image.LANCZOS)
    return piece


def build_year(year, part=1, ranges=None):
    ocrs = load_ocr(year)
    if part == 1:
        page_list = ranges or sorted(ocrs)
        got = detect_q(ocrs, page_list)
        got = {k: v for k, v in got.items() if 1 <= k <= 36}
    else:
        page_list = ranges
        got = detect_q(ocrs, page_list, part=part)
        got = {k: v for k, v in got.items() if 1 <= k <= 8}
    return ocrs, page_list, got


def sheet(paths, out, per=6, width=460):
    from PIL import ImageDraw
    ims = []
    for p in paths:
        im = Image.open(p).convert("RGB")
        r = width / im.width
        ims.append((os.path.basename(p), im.resize((width, int(im.height * r)), Image.LANCZOS)))
    cols = 2
    rows = (len(ims) + cols - 1) // cols
    hh = sum(im.height + 26 for _, im in ims[0:per]) if ims else 0
    # 簡單排版：固定列高
    cellh = max(im.height for _, im in ims) + 26 if ims else 100
    canvas = Image.new("RGB", (cols * width + 20, rows * cellh + 10), "white")
    dr = ImageDraw.Draw(canvas)
    for i, (name, im) in enumerate(ims):
        cx = (i % cols) * width + 10
        cy = (i // cols) * cellh + 6
        canvas.paste(im, (cx, cy + 20))
        dr.text((cx + 2, cy + 2), name, fill="red")
    canvas.save(out)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    # 需要人工指定的年份配置：{year: {part1_pages: [...], p2: {部號: [頁...]}}}
    cfg_path = os.path.join(ROOT, "scratch", "physpp", "config.json")
    cfg = json.load(open(cfg_path, encoding="utf-8")) if os.path.exists(cfg_path) else {}
    years = [a for a in sys.argv[1:] if not a.startswith("--")]
    for year in years:
        c = cfg.get(year, {})
        if not c:
            print("!! %s 未配置頁範圍（scratch/physpp/config.json）" % year)
            continue
        os.makedirs(os.path.join(OUTDIR, year), exist_ok=True)
        os.makedirs(CROPDIR, exist_ok=True)
        ocrs = load_ocr(year)
        recs = []
        # ---- 卷一 MC ----
        pages = c["part1_pages"]
        got = {k: v for k, v in detect_q(ocrs, pages).items() if 1 <= k <= 36}
        miss = fill_missing(year, got, pages, range(1, 37))
        # 手工補錄：某些年份的題號掃描太淡，OCR 與條帶都認不出（2013 Q7／Q11、2020 Q5／Q6）
        for k, v in (c.get("manual_q") or {}).items():
            got[int(k)] = (int(v[0]), int(v[1]))
        print("%s 卷一 認到 %d/36%s" % (year, len(got), ("（條帶補 %s）" % miss) if miss else ""))
        seq = sorted(got.items())
        nocross = {int(k) for k in (c.get("no_cross") or [])}
        for i, (n, (pg, y)) in enumerate(seq):
            if i + 1 < len(seq) and n not in nocross:
                npg, ny = seq[i + 1][1]
            elif n not in nocross and i + 1 >= len(seq):
                npg, ny = seq[-1][1][0], 10 ** 6
            else:
                npg, ny = pg, 10 ** 6
            bot = body_bottom(year, pg, ocrs[pg])
            if n in nocross:
                # 本頁最後一題：底緣用「最後一個文字塊」而不是墨跡，
                # 2024 掃描帶黑框，墨跡底緣會一路吃到頁底，裁出大片空白。
                _h = ocrs[pg]["H"]
                _lasty = max([b["y2"] for b in ocrs[pg]["blocks"] if b["y2"] < _h * 0.86] or [bot])
                bot_eff = min(bot, _lasty + 220)
            else:
                bot_eff = bot
            top = body_top(ocrs[npg], ocrs[npg]["H"]) if npg != pg else 0
            im = crop_one(year, ocrs, pg, y, npg, min(ny, 10 ** 6), bot_eff, top)
            fn = "q%02d.webp" % n
            im.save(os.path.join(OUTDIR, year, fn), "WEBP", quality=WEBP_Q, method=5)
            recs.append({"paper": 1, "qnum": n, "img": "img/pp/phys/%s/%s" % (year, fn),
                         "page": pg, "crossPage": npg != pg,
                         "text": text_of(ocrs, pg, y, npg, ny, bot)})
        # ---- 卷二 MC ----
        for part, pages2 in (c.get("p2") or {}).items():
            got2 = {k: v for k, v in detect_q(ocrs, pages2, part=int(part)).items() if 1 <= k <= 8}
            miss2 = fill_missing_p2(year, got2, pages2, int(part))
            for k, v in (c.get("manual_p2") or {}).items():
                kp, kn = k.split(".")
                if int(kp) == int(part):
                    got2[int(kn)] = (int(v[0]), int(v[1]))
            print("%s 卷二 Q%s 認到 %d/8%s" % (year, part, len(got2),
                                             ("（補 %s）" % miss2) if miss2 else ""))
            seq2 = sorted(got2.items())
            for i, (n, (pg, y)) in enumerate(seq2):
                npg, ny = (seq2[i + 1][1] if i + 1 < len(seq2) else (seq2[-1][1][0], 10 ** 6))
                bot = body_bottom(year, pg, ocrs[pg])
                top = body_top(ocrs[npg], ocrs[npg]["H"]) if npg != pg else 0
                im = crop_one(year, ocrs, pg, y, npg, ny, bot, top)
                fn = "p2_%s_q%d.webp" % (part, n)
                im.save(os.path.join(OUTDIR, year, fn), "WEBP", quality=WEBP_Q, method=5)
                recs.append({"paper": 2, "part": "Q" + part, "qnum": n,
                             "img": "img/pp/phys/%s/%s" % (year, fn),
                             "page": pg, "crossPage": npg != pg,
                             "text": text_of(ocrs, pg, y, npg, ny, bot)})
        json.dump(recs, open(os.path.join(CROPDIR, "crops_%s.json" % year), "w", encoding="utf-8"),
                  ensure_ascii=False, indent=1)
        print("  -> %d 張圖" % len(recs))
        if "--sheet" in sys.argv:
            paths = [os.path.join(ROOT, "site", r["img"]) for r in recs]
            sheet(paths, os.path.join(CROPDIR, "sheet_%s.png" % year))


def fill_missing_p2(year, got, pages, part):
    from rapidocr_onnxruntime import RapidOCR
    global _ENG
    try:
        _ENG
    except NameError:
        _ENG = RapidOCR()
    missing = [n for n in range(1, 9) if n not in got]
    if not missing:
        return []
    fixed = []
    for pg in pages:
        p = os.path.join(WORK, year, "p%03d.jpg" % pg)
        im = Image.open(p).convert("RGB")
        crop = im.crop((int(im.width * 0.10), 0, int(im.width * 0.22), im.height))
        res, _ = _ENG(np.array(crop))
        for box, txt, score in (res or []):
            m = re.match(r"^[\*＊]?\s*(\d)\s*[.．]\s*(\d)\s*$", txt.strip())
            if not m or int(m.group(1)) != part:
                continue
            n = int(m.group(2))
            if n in missing and n not in got:
                got[n] = (pg, int(min(p[1] for p in box)))
                fixed.append(n)
    return sorted(fixed)


if __name__ == "__main__":
    main()
