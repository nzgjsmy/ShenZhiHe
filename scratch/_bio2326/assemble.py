# -*- coding: utf-8 -*-
"""组装 2023-2026 MC 草稿（含 topic / img / optImg），输出 scratch/_bio2326/mc_draft.json"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))

TOPICS = {
 "2023": "bio02 bio02 bio06 bio03 bio11 bio11 bio21 bio21 bio07 bio19 bio21 bio10 bio02 bio10 bio04 bio04 bio04 bio06 bio15 bio16 bio19 bio19 bio19 bio28 bio28 bio25 bio26 bio26 bio29 bio26 bio03 bio18 bio18 bio13 bio13 bio23".split(),
 "2024": "bio09 bio25 bio03 bio11 bio11 bio11 bio09 bio09 bio09 bio21 bio29 bio29 bio29 bio28 bio28 bio25 bio25 bio25 bio10 bio05 bio06 bio15 bio15 bio15 bio15 bio16 bio15 bio15 bio13 bio15 bio15 bio19 bio19 bio19 bio28 bio23".split(),
 "2025": "bio02 bio02 bio02 bio06 bio06 bio06 bio08 bio08 bio04 bio04 bio04 bio03 bio03 bio03 bio08 bio12 bio15 bio15 bio21 bio09 bio09 bio15 bio21 bio09 bio11 bio11 bio25 bio29 bio26 bio16 bio16 bio23 bio23 bio23 bio23 bio23".split(),
 "2026": "bio02 bio03 bio06 bio26 bio04 bio04 bio07 bio04 bio04 bio08 bio05 bio07 bio19 bio15 bio10 bio10 bio10 bio25 bio25 bio26 bio25 bio23 bio12 bio12 bio14 bio14 bio19 bio19 bio19 bio19 bio23 bio10 bio10 bio29 bio28 bio28".split(),
}

IMG = {
 "2023": {1:"f01",2:"f01",3:"f01",5:"f05",6:"f05",7:"f07",8:"f07",10:"f10",12:"f12",13:"f12",14:"f12",
          22:"f22",23:"f22",24:"f24",25:"f24",26:"f26",27:"f27",28:"f27",31:"f31",32:"f32",33:"f32",
          34:"f34",35:"f34"},
 "2024": {3:"f03",4:"f04",5:"f04",6:"f04",8:"f08",9:"f08",12:"f12",13:"f12",14:"f14",15:"f15",
          19:"f19",20:"f19",27:"f27",28:"f27",32:"f32",33:"f32",34:"f34",35:"f34"},
 "2025": {1:"f01",2:"f01",5:"f05",6:"f05",8:"f08",9:"f09",10:"f10",11:"f10",17:"f17",18:"f18",
          24:"f24",25:"f25",26:"f25",28:"f28",29:"f29",31:"f31",32:"f32",33:"f33",34:"f33"},
 "2026": {5:"f05",6:"f05",8:"f08",9:"f09",10:"f10",11:"f11",14:"f14",15:"f15",16:"f15",17:"f17",
          18:"f18",19:"f19",20:"f20",23:"f23",24:"f23",25:"f25",26:"f26",27:"f27",28:"f27",29:"f27",
          31:"f31",32:"f32",33:"f32",34:"f32",35:"f35",36:"f35"},
}
OPT = {"2023": {6:"o06", 36:"o36"},
       "2024": {5:"o05"},
       "2025": {10:"o10", 24:"o24", 28:"o28"},
       "2026": {26:"o26"}}

draft = {}
for y in ("2023", "2024", "2025", "2026"):
    qs = json.load(open(os.path.join(HERE, "mc_%s.json" % y), encoding="utf-8"))
    topics = TOPICS[y]
    assert len(topics) == 36
    out = []
    for n in range(1, 37):
        q = qs[str(n)]
        rec = {
            "id": "pp_%s_q%d" % (y, n),
            "year": y,
            "qnum": n,
            "pct": q["pct"],
            "topic": topics[n - 1],
            "q": q["q"],
            "options": q["options"],
            "answer": q["answer"],
            "explanation": "",
            "explSource": "notes",
        }
        if n in IMG[y]:
            rec["img"] = "img/pp/%s/%s.webp" % (y, IMG[y][n])
        if n in OPT[y]:
            rec["optImg"] = "img/pp/%s/%s.webp" % (y, OPT[y][n])
        rec["page"] = q["page"]
        out.append(rec)
    draft[y] = out

json.dump(draft, open(os.path.join(HERE, "mc_draft.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("draft ok", sum(len(v) for v in draft.values()))
