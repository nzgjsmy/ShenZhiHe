# -*- coding: utf-8 -*-
"""把 scratch/physpp/p1_<年>.md（@@ <題號>）導入 data/phys/_lq_p1.json 的卷一乙部 guide。

只寫 guide / guideSrc / guideKind（self），其餘欄位不動。
用法：python scratch/physpp/apply_p1_guide.py 2012
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "data", "phys", "_lq_p1.json")
SRC = ("本題解按原卷題目、分數與 DSE 物理科評分慣例自編，逐小問列出預期得分點、"
       "算式與易錯位；考評局未另附此卷的公開評卷參考，**並非官方標準答案**。")


def parse_md(path):
    out, key, buf = {}, None, []
    for line in open(path, encoding="utf-8").read().split("\n"):
        m = re.match(r"^@@\s*(\S+)\s*$", line)
        if m:
            if key:
                out[key] = "\n".join(buf).strip()
            key, buf = m.group(1), []
        elif key is not None:
            buf.append(line)
    if key:
        out[key] = "\n".join(buf).strip()
    return {k: v for k, v in out.items() if v}


def main():
    if len(sys.argv) < 2:
        print("usage: apply_p1_guide.py <year>")
        return 1
    year = sys.argv[1]
    md = os.path.join(ROOT, "scratch", "physpp", "p1_%s.md" % year)
    if not os.path.exists(md):
        print("!! missing", md)
        return 1
    g = parse_md(md)
    d = json.load(open(DATA, encoding="utf-8"))
    qs = d["years"].get(year) or []
    hit = 0
    for q in qs:
        txt = g.get(str(q["qnum"]))
        if txt:
            q["guide"] = txt
            q["guideSrc"] = SRC
            q["guideKind"] = "self"
            hit += 1
            print("set", q["id"], len(txt))
        else:
            print("miss", q["id"])
    keys = {str(q["qnum"]) for q in qs}
    extra = sorted(set(g) - keys)
    if extra:
        print("warn extra keys:", extra)
    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s: %d/%d guides written" % (year, hit, len(qs)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
