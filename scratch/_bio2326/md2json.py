# -*- coding: utf-8 -*-
"""mc_20xx.md（人工转写）-> JSON 草稿（未含 explanation）
输出 scratch/_bio2326/mc_<year>.json
答案来自 answers.json
"""
import json, os, re, sys
from opencc import OpenCC

HERE = os.path.dirname(os.path.abspath(__file__))
cc = OpenCC("s2t")


def load_ans(year):
    d = json.load(open(os.path.join(HERE, "answers.json"), encoding="utf-8"))
    out = {}
    for tok in d[year].split():
        m = re.match(r"(\d+)([A-D])(\d+)", tok)
        out[int(m.group(1))] = (m.group(2), int(m.group(3)))
    return out


def parse(year):
    path = os.path.join(HERE, "mc_%s.md" % year)
    txt = open(path, encoding="utf-8").read()
    ans = load_ans(year)
    blocks = re.split(r"\n## Q", "\n" + txt)
    qs = {}
    for blk in blocks:
        m = re.match(r"(\d+)", blk)
        if not m:
            continue
        qnum = int(m.group(1))
        head = blk.split("\n", 1)[0]
        mp = re.search(r"p(\d+)", head)
        page = int(mp.group(1)) if mp else None
        body = blk.split("\n", 1)[1] if "\n" in blk else ""
        lines = [l.rstrip() for l in body.split("\n")]
        stem = []
        opts = {}
        ansv = None
        cur_opt = None
        table_cols = None
        for l in lines:
            if not l.strip():
                continue
            if l.startswith("Q: "):
                stem.append(l[3:].strip())
                cur_opt = None
                continue
            if l.startswith("ans "):
                ansv = l.split()[1]
                continue
            # 一行内多个选项 A ... B ... C ... D ...
            if re.match(r"^A\b", l) and re.search(r"\s+B\b", l) and re.search(r"\s+C\b", l) and re.search(r"\s+D\b", l):
                parts = re.split(r"\s+(?=[B-D]\b)", l)
                if len(parts) == 4:
                    for p in parts:
                        k = p[0]
                        v = re.sub(r"\s{2,}", " | ", p[1:].strip())
                        opts[k] = v
                    cur_opt = None
                    continue
            # 选项
            mo = re.match(r"^([A-D])[\.\s]+(.*)$", l)
            if mo:
                k = mo.group(1)
                v = re.sub(r"\s{2,}", " | ", mo.group(2).strip())
                if k not in opts:
                    opts[k] = v
                    cur_opt = k
                else:
                    opts[k] += " " + v
                continue
            if cur_opt and (l.startswith("  ") or l.startswith("　")):
                opts[cur_opt] += " " + l.strip()
                continue
            stem.append(l.strip())
        a, pct = ans[qnum]
        if a != ansv: print("MISMATCH", year, qnum, "official", a, "mine", ansv)
        qs[qnum] = {
            "qnum": qnum, "page": page, "pct": pct, "answer": a,
            "q": cc.convert("\n".join(stem)),
            "options": [{"k": k, "v": cc.convert(opts[k])} for k in "ABCD" if k in opts],
            "raw_opts": opts,
        }
    return qs


if __name__ == "__main__":
    for y in ("2023", "2024", "2025", "2026"):
        qs = parse(y)
        print(y, len(qs), "bad opts:", [k for k, v in qs.items() if len(v["options"]) != 4])
        json.dump(qs, open(os.path.join(HERE, "mc_%s.json" % y), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
