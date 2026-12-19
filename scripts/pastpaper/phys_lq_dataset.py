# -*- coding: utf-8 -*-
"""合成物理卷一乙部（結構式題目）→ data/phys/_lq_p1.json（lq-v1 schema）。

只放「題目本體」：原卷頁圖 + 題號 + 分值合計；題解（guide）之後補。
分值合計若不等於 84（卷一 120 分制：甲部 36＋乙部 84），標 needsReview，
前端會顯示「待核對」徽章。

用法：
  python scripts/pastpaper/phys_lq_dataset.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "scratch", "physpp")
OUT = os.path.join(ROOT, "data", "phys", "_lq_p1.json")
OUT2 = os.path.join(ROOT, "data", "phys", "_lq.json")
PART_LETTER = {1: "A", 2: "B", 3: "C", 4: "D"}

EXPECT_MARKS = 84


def load_prev(path):
    """保留已寫好的 guide／guideSrc／guideKind：重建只更新題目與分值，不能抹掉題解。"""
    if not os.path.exists(path):
        return {}
    d = json.load(open(path, encoding="utf-8"))
    return {(y, q["id"]): q for y, qs in (d.get("years") or {}).items() for q in qs}


def keep_guide(q, prev):
    old = prev.get((q["year"], q["id"]))
    if old:
        for k in ("guide", "guideSrc", "guideKind"):
            if old.get(k):
                q[k] = old[k]


def main():
    years = {}
    for y in ["2012", "2013", "2014", "2015", "2016", "2017", "2018",
              "2019", "2020", "2021", "2022", "2023", "2024", "2025"]:
        f = os.path.join(WORK, "lq_p1_%s.json" % y)
        if not os.path.exists(f):
            continue
        rows = json.load(open(f, encoding="utf-8"))
        if not rows:
            continue
        items = []
        for r in rows:
            q = {
                "id": "lq_phys_%s_q%d" % (y, r["qnum"]),
                "year": y,
                "paper": 1,
                "qnum": str(r["qnum"]),
                "part": "B",
                "partName": "乙部 · 結構式題目",
                "chapter": "",
                "stem": "",
                "imgs": r["imgs"],
                "figRefs": [],
                "subqs": [],
                "marksTotal": r["marks"],
                "page": r["pages"][0] if r["pages"] else 0,
            }
            if r["marks"] and r["marks"] != EXPECT_MARKS:
                # 單題分值不合理（0 或 > 20）也要標
                pass
            items.append(q)
        total = sum(q["marksTotal"] for q in items)
        if total != EXPECT_MARKS:
            for q in items:
                q["needsReview"] = True
        years[y] = items
        print("%s: %d 題、%d 分%s" % (y, len(items), total,
                                     "" if total == EXPECT_MARKS else "（待核對）"))

    # ---- 卷二：四部各一道 10 分結構題 ----
    years2 = {}
    for y in ["2012", "2013", "2014", "2015", "2016", "2017", "2018",
              "2019", "2020", "2021", "2022", "2023", "2024", "2025"]:
        f = os.path.join(WORK, "lq_p2_%s.json" % y)
        if not os.path.exists(f):
            continue
        rows = json.load(open(f, encoding="utf-8"))
        if not rows:
            continue
        items = []
        for r in rows:
            items.append({
                "id": "lq_phys_%s_p2q%d" % (y, r["part"]),
                "year": y,
                "paper": 2,
                "qnum": str(r["part"]),
                "part": PART_LETTER.get(r["part"], "A"),
                "partName": r.get("partName") or "選修部分",
                "chapter": "",
                "stem": "",
                "imgs": r["imgs"],
                "figRefs": [],
                "subqs": [],
                "marksTotal": r.get("marks", 10),
                "page": r["pages"][0] if r["pages"] else 0,
            })
        years2[y] = items
        print("%s 卷二：%d 道、%d 頁圖" % (y, len(items), sum(len(r["imgs"]) for r in rows)))

    # 保留既有 guide（否則每次重建都會抹走題解）
    prev2 = load_prev(OUT2)
    for y in years2:
        for q in years2[y]:
            keep_guide(q, prev2)
    prev1 = load_prev(OUT)
    for y in years:
        for q in years[y]:
            keep_guide(q, prev1)

    doc2 = {
        "id": "lq_phys",
        "title": "DSE 物理 卷二（選修部分）結構題",
        "description": ("物理科卷二四部（天文／原子世界／能量／醫學物理），每部一道 10 分結構題，"
                        "2012–2025。題目以原卷頁圖呈現，題解整理中。"),
        "schema": "lq-v1",
        "paper": 2,
        "years": years2,
    }
    json.dump(doc2, open(OUT2, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("卷二合計 %d 道 → %s" % (sum(len(v) for v in years2.values()), OUT2))

    doc = {
        "id": "lq1_phys",
        "title": "DSE 物理 卷一乙部（結構式題目）",
        "description": ("物理科卷一乙部（Section B）結構式題目，2012–2025。"
                        "題目以原卷頁圖呈現（含圖表與答題橫線），題解整理中。"),
        "schema": "lq-v1",
        "paper": 1,
        "years": years,
    }
    json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    n = sum(len(v) for v in years.values())
    print("合計 %d 題 → %s" % (n, OUT))


if __name__ == "__main__":
    main()
