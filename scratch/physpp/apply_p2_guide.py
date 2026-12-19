# -*- coding: utf-8 -*-
"""把 scratch/physpp/p2_<年>.md（@@ 1 / @@ 2 / @@ 3 / @@ 4）導入 data/phys/_lq.json 的卷二 guide。

只寫 guide / guideSrc / guideKind（self），其餘欄位不動。
用法：python scratch/physpp/apply_p2_guide.py 2014
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DATA = os.path.join(ROOT, "data", "phys", "_lq.json")
SRC = ("本題解按原卷題目、分數與 DSE 物理科（選修部分）評分慣例自編，逐小問列出預期得分點、"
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
        print("usage: apply_p2_guide.py <year>")
        return 1
    year = sys.argv[1]
    md = os.path.join(ROOT, "scratch", "physpp", "p2_%s.md" % year)
    if not os.path.exists(md):
        print("!! missing", md)
        return 1
    g = parse_md(md)
    d = json.load(open(DATA, encoding="utf-8"))
    qs = d["years"].get(year) or []
    hit = 0
    for i, q in enumerate(qs, 1):
        txt = g.get(str(i))
        if txt:
            q["guide"] = txt
            q["guideSrc"] = SRC
            q["guideKind"] = "self"
            hit += 1
            print("set", q["id"], len(txt))
        else:
            print("miss", q["id"])
    if len(g) > len(qs):
        print("warn extra keys:", sorted(g)[len(qs):])
    json.dump(d, open(DATA, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("%s: %d/%d guides written" % (year, hit, len(qs)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
