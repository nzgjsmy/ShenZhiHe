# -*- coding: utf-8 -*-
"""物理卷二（選修部分）結構式題目：每部 1 道 10 分題，逐題裁頁圖。

卷二四部（天文／原子世界／能量／醫學物理），每部 = 8 道 MC + 1 道結構式題目（10 分）。
結構題緊接在該部 MC 之後，頁數 1–2 頁。

輸出：
  site/img/lq/phys/<年>/p2<部>q1p<k>.webp
  scratch/physpp/lq_p2_<年>.json

用法：
  python scripts/pastpaper/phys_lq_build.py 2012   # 先跑卷一乙部，再用本腳本
  python scripts/pastpaper/phys_lq_p2_build.py
"""
import json
import os
import re
import sys

from PIL import Image

import phys_lq_build as LB

ROOT = LB.ROOT
WORK = LB.WORK
OUT = LB.OUT
WORK2 = LB.WORK2

PART_NAME = {1: "甲部 · 天文學和航天科學", 2: "乙部 · 原子世界",
             3: "丙部 · 能量及能源的使用", 4: "丁部 · 醫學物理學"}


def build(year):
    ocrs = {d["page"]: d for d in json.load(open(os.path.join(WORK, year, "ocr.json"),
                                                  encoding="utf-8"))}
    cfg = json.load(open(os.path.join(WORK2, "config.json"), encoding="utf-8"))
    p2 = (cfg.get(year) or {}).get("p2") or {}
    if not p2:
        print("!! %s 沒有卷二頁範圍" % year)
        return []
    ranges = {int(k): v for k, v in p2.items()}
    # 每部的完整範圍＝本部標題頁 → 下一部標題頁前一頁（最後一部到評卷參考前）
    starts = {part: min(pages) for part, pages in ranges.items()}
    ms_page = None
    for pg in sorted(ocrs):
        if pg < 15:      # 封面／前言也提「評卷參考」，不能算
            continue
        t = " ".join(b["txt"] for b in ocrs[pg]["blocks"])
        if re.search(r"評卷|评卷|閱卷|阅卷", t[:200]) and ("參考" in t or "参考" in t):
            ms_page = pg
            break
    # 結構題起始頁：人工核對過的表（config 的 lq_p2_start）。
    # 自動搜「結構式題目」標題在 2021–2025 會被「多項選擇題」與 OCR 異體字搞亂，
    # 56 頁逐部看一遍是最省事的做法，之後重跑都用這張表。
    manual = (cfg.get(year) or {}).get("lq_p2_start") or {}
    heads = []
    for part in sorted(starts):
        head = starts[part]
        nxt = [starts[q] for q in starts if starts[q] > head]
        end = (min(nxt) - 1) if nxt else ((ms_page - 1) if ms_page else max(ocrs))
        if end < head:
            end = head + 1
        st = manual.get(str(part))
        if st is None:
            st = max(head, end - 1)
            print("  （%s Q%d 未有手工起始頁，用部末 p%d）" % (year, part, st))
        end = max(end, int(st) + 1)
        heads.append((part, int(st), end))

    recs = []
    for i, (part, st, end) in enumerate(heads):
        imgs, pages = [], []
        # 結構題最多 2 頁；部末兜底時 end 可能一路到卷末，這裡硬截 3 頁
        for pg in range(st, min(end, st + 2) + 1):
            if pg not in ocrs:
                continue
            if ms_page and pg >= ms_page:   # 評卷參考不屬於題目
                break
            if ms_page and pg >= ms_page:   # 評卷參考不屬於題目
                break
            im = LB.crop_page(year, pg, ocrs[pg])
            if im.height < 200:
                continue
            fn = "p2%sq1p%d.webp" % (part, len(imgs) + 1)
            im.save(os.path.join(OUT, year, fn), "WEBP", quality=LB.WEBP_Q, method=5)
            imgs.append("img/lq/phys/%s/%s" % (year, fn))
            pages.append(pg)
        recs.append({"year": year, "paper": 2, "part": part, "qnum": "1",
                     "partName": PART_NAME.get(part, "Q%d" % part),
                     "imgs": imgs, "pages": pages, "marks": 10})
    print("%s 卷二結構題 %d 道、頁圖 %d 張" %
          (year, len(recs), sum(len(r["imgs"]) for r in recs)))
    json.dump(recs, open(os.path.join(WORK2, "lq_p2_%s.json" % year), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return recs


def main():
    years = sys.argv[1:] or ["2012", "2013", "2014", "2015", "2016", "2017", "2018",
                             "2019", "2020", "2021", "2022", "2023", "2024", "2025"]
    for y in years:
        build(y)


if __name__ == "__main__":
    main()
