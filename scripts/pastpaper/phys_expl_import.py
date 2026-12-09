# -*- coding: utf-8 -*-
"""把 scratch/physpp/expl_<年>.md 的題解稿導入 data/phys/_pastpaper.json。

只寫 explanation / explSource 兩個欄位，不動其他（符合 AGENTS.md 保護規則）。

md 格式（`@@` 開頭的行是題號標記，其餘屬上一題）：
    @@ 01
    題解正文（可多段、可 markdown）
    @@ 02
    ...

試運行：python scripts/pastpaper/phys_expl_import.py 2013 --dry
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.path.join(ROOT, "scratch", "physpp")
DATA = os.path.join(ROOT, "data", "phys", "_pastpaper.json")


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
        print("usage: phys_expl_import.py <year> [--dry]")
        return 1
    year = sys.argv[1]
    dry = "--dry" in sys.argv
    md = os.path.join(WORK, "expl_%s.md" % year)
    if not os.path.exists(md):
        print("!! 找不到 %s" % md)
        return 1
    guides = parse_md(md)

    # 產生 expl_<年>.json（保留給 phys_mc_dataset.py 重建時使用）
    jp = os.path.join(WORK, "expl_%s.json" % year)
    payload = {k: {"explanation": v, "explSource": "self"} for k, v in guides.items()}
    if not dry:
        with open(jp, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)

    d = json.load(open(DATA, encoding="utf-8"))
    qs = d["years"].get(year) or []
    if not qs:
        print("!! _pastpaper.json 沒有 %s 年" % year)
        return 1

    hit, miss = 0, []
    for q in qs:
        key = ("%02d" % q["qnum"]) if q["paper"] == 1 else str(q["qnum"])
        txt = guides.get(key)
        if txt:
            q["explanation"] = txt
            q["explSource"] = "self"
            hit += 1
        else:
            miss.append(key)

    print("%s：題庫 %d 題，稿 %d 段，命中 %d，未寫 %d" % (year, len(qs), len(guides), hit, len(miss)))
    if miss:
        print("  未寫：%s" % " ".join(miss))
    extra = set(guides) - {("%02d" % q["qnum"]) if q["paper"] == 1 else str(q["qnum"]) for q in qs}
    if extra:
        print("  ⚠️ 稿中有題庫不存在的鍵：%s" % " ".join(sorted(extra)))
    if dry:
        print("  (dry run，未寫檔)")
        return 0
    with open(DATA, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    print("  ✓ 已寫入 %s" % os.path.relpath(DATA, ROOT))
    return 0


if __name__ == "__main__":
    sys.exit(main())
