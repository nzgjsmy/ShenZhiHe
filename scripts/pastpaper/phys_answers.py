# -*- coding: utf-8 -*-
"""從評卷參考的答案表頁抽出「題號 → 答案 + 答對率」。

物理卷一甲部答案表：**兩列排版**。左列 1.–25.、右列 26.–36.，每行 `題號 答案 (答對率%)`。
卷二各部答案表：一頁四個部、每部 8 題，四欄排版，每格 `部號.題號 答案 (答對率%)`
（如 `2.A (35%)`）。

題號 OCR 常掉（2012 把「8.」讀成「18」、第 9 題整塊丟失），
所以**按欄內 y 順序賦題號**，答案數對得上時最可靠；不對時印警告，再由人工核對。

輸出 scratch/physpp/answers_<year>.json（卷一）／answers_<year>_p2.json（卷二）

用法：
  python scripts/pastpaper/phys_answers.py 2012 60
  python scripts/pastpaper/phys_answers.py 2012 67,68,69,70 --part 2
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "scratch", "_phys_pages")
OUT = os.path.join(ROOT, "scratch", "physpp")

RE_ANS = re.compile(r"^([A-D])\s*[\(（]\s*(\d{1,3})\s*[%％]?\s*[\)）]?$")
RE_NUM = re.compile(r"^(\d{1,2})\s*[.．]?$")
RE_P2ANS = re.compile(r"^(\d{1,2})\s*[.．]\s*([A-D])\s*[\(（]\s*(\d{1,3})\s*[%％]?\s*[\)）]?$")


def cols_of(items, k):
    """按 x 把答案塊分成 k 欄（一維 k-means）。"""
    if not items:
        return []
    xs = [i[3] for i in items]
    lo, hi = min(xs), max(xs)
    cent = [lo + (hi - lo) * (j + 0.5) / k for j in range(k)]
    for _ in range(40):
        groups = [[] for _ in range(k)]
        for it in items:
            j = min(range(k), key=lambda q: abs(it[3] - cent[q]))
            groups[j].append(it)
        for j in range(k):
            if groups[j]:
                cent[j] = sum(x[3] for x in groups[j]) / len(groups[j])
    return [sorted(g, key=lambda z: z[4]) for g in groups]


def parse_p1(year, pages):
    ocrs = {d["page"]: d for d in json.load(open(os.path.join(WORK, year, "ocr.json"),
                                                  encoding="utf-8"))}
    anss = []
    for pg in pages:
        o = ocrs[pg]
        for b in o["blocks"]:
            t = b["txt"].strip().replace(" ", "")
            m = RE_ANS.match(t)
            if m:
                anss.append((m.group(1), int(m.group(2)), b["x"], b["y"], pg))
    if not anss:
        return {}, ["沒有答案塊"]
    axs = sorted(a[2] for a in anss)
    mid = (axs[0] + axs[-1]) / 2        # 兩列相距 400px，取極值中點最穩（用中位數會切在左列中間）
    left = sorted([a for a in anss if a[2] <= mid], key=lambda a: a[3])
    right = sorted([a for a in anss if a[2] > mid], key=lambda a: a[3])
    got, warn = {}, []
    for col, start in ((left, 1), (right, 26)):
        for i, (ans, pct, ax, ay, pg) in enumerate(col):
            n = start + i
            got[str(n)] = {"ans": ans, "pct": pct, "page": pg}
        if col:
            print("  %s 欄 %d 條 → 題 %d–%d" % ("左" if start == 1 else "右", len(col),
                                             start, start + len(col) - 1))
    if len(left) != 25:
        warn.append("左欄 %d 條（應 25）" % len(left))
    if len(right) != 11:
        warn.append("右欄 %d 條（應 11）" % len(right))
    return got, warn


def parse_p2(year, pages):
    ocrs = {d["page"]: d for d in json.load(open(os.path.join(WORK, year, "ocr.json"),
                                                  encoding="utf-8"))}
    got, warn = {}, []
    for idx, pg in enumerate(pages):
        o = ocrs[pg]
        items = []
        for b in o["blocks"]:
            t = b["txt"].strip().replace(" ", "")
            m = RE_P2ANS.match(t)
            if m and b["y"] < o["H"] * 0.30:
                items.append((int(m.group(1)), m.group(2), int(m.group(3)), b["x"], b["y"]))
        if not items:
            continue
        # 每頁一個部（甲/乙/丙/丁），部號＝頁序；表內「題號.答案 (答對率)」四欄排版
        part = idx + 1
        if len(items) != 8:
            warn.append("p%d 部 %d 只有 %d 題答案" % (pg, part, len(items)))
        # 題號直接寫在格子裡（「3.A(53%)」），不必靠欄序推算；重複才算異常
        for n, ans, pct, x, y in items:
            key = "%d.%d" % (part, n)
            if key in got:
                warn.append("p%d 題 %s 重複（%s / %s）" % (pg, key, got[key]["ans"], ans))
                continue
            got[key] = {"ans": ans, "pct": pct, "page": pg}
    return got, warn


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    year = sys.argv[1]
    pages = [int(x) for x in sys.argv[2].split(",")]
    part = 2 if "--part" in sys.argv and sys.argv[sys.argv.index("--part") + 1] == "2" else 1
    if part == 1:
        got, warn = parse_p1(year, pages)
        want = {str(i) for i in range(1, 37)}
    else:
        got, warn = parse_p2(year, pages)
        want = {"%d.%d" % (p, n) for p in range(1, 5) for n in range(1, 9)}
    miss = sorted(want - set(got), key=lambda s: (len(s), s))
    print("%s %s：%d 條，缺 %s" % (year, "卷一" if part == 1 else "卷二",
                                  len(got), miss if miss else "無"))
    for w in warn[:20]:
        print("  !", w)
    os.makedirs(OUT, exist_ok=True)
    fn = os.path.join(OUT, "answers_%s%s.json" % (year, "" if part == 1 else "_p2"))
    json.dump(got, open(fn, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("  ->", fn)


if __name__ == "__main__":
    main()
