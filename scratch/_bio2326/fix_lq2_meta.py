# -*- coding: utf-8 -*-
import json
BASE = "scratch/_bio2326/"
D = {}
for y in ("2024", "2025", "2026"):
    L = json.load(open(BASE + "lq2_%s.json" % y, encoding="utf-8"))
    D[y] = {q["id"]: q for q in L}

# ---------- 2024 2(a) ----------
q = D["2024"]["lq_2024_q2_a"]
s = q["stem"]; k = s.find("\n\n在 2005 年")
assert k > 0
q["stem"] = s[:k].strip()
q["subqs"][1]["q"] = s[k+2:].strip()

# ---------- 2024 2(b) ----------
q = D["2024"]["lq_2024_q2_b"]
s = q["stem"]; k = s.find("\n\n下圖顯示在四個固着")
assert k > 0
head = s[:k].strip(); rest = s[k+2:]
m = rest.find("\n\n某巨蛾物種")
assert m > 0
q["stem"] = head
q["subqs"][2]["q"] = rest[:m].strip() + "\n\n" + q["subqs"][2]["q"]
q["subqs"][3]["q"] = rest[m+2:].strip()

# ---------- 2024 3(b) ----------
q = D["2024"]["lq_2024_q3_b"]
s = q["stem"]; k = s.find("\n\n為了測試高脂高糖")
assert k > 0
q["stem"] = s[:k].strip()
q["subqs"][7]["q"] = s[k+2:].strip()
q["subqs"][0]["q"] = "就這項探究的實驗設計："
q["subqs"][3]["q"] = "就上表所示實驗組與對照組的結果："

# ---------- 2024 4(a) ----------
q = D["2024"]["lq_2024_q4_a"]
s = q["stem"]
i1 = s.find("(i) 以下示意圖"); i2 = s.find("(ii) 在一次溫室試驗"); i3 = s.find("該生物科技公司揀選")
assert 0 < i1 < i2 < i3
para_i = s[i1+4:i2].strip()
para_ii = s[i2+4:i3].strip()
para_iii = s[i3:].strip()
q["stem"] = s[:i1].strip()
q["subqs"][0]["q"] = para_i + "\n\n構造 X 是什麼？描述這構造在轉化過程中的角色。"
q["subqs"][1]["q"] = para_ii
q["subqs"][4]["q"] = para_iii

# ---------- 2025 2(a) ----------
q = D["2025"]["lq_2025_q2_a"]
s = q["stem"]; k = s.find("\n\n以下棒形圖顯示香港")
assert k > 0
q["stem"] = s[:k].strip()
q["subqs"][1]["q"] = s[k+2:].strip()

# ---------- 2025 2(b) ----------
q = D["2025"]["lq_2025_q2_b"]
q["subqs"][1]["q"] = "就上表所示的六塊土地數據："

# ---------- 2025 4(a) ----------
q = D["2025"]["lq_2025_q4_a"]
q["subqs"][1]["q"] = "就上述植株實驗的結果："

# ---------- 2025 4(b) ----------
q = D["2025"]["lq_2025_q4_b"]
s = q["stem"]
i1 = s.find("\n\n(i) 提出用基因治療")
i2 = s.find("\n\n在另一項研究中")
assert 0 < i1 < i2
stem_new = s[:i1].strip()
para_ii = s[s.find("(ii) ")+5:i2].strip()
para_iii = s[i2+2:].strip()
q["stem"] = stem_new
q["subqs"][0]["q"] = "提出用基因治療醫治某種疾病的一種途徑。"
q["subqs"][1]["q"] = para_ii
q["subqs"][4]["q"] = para_iii

# ---------- 2026 1(a) ----------
q = D["2026"]["lq_2026_q1_a"]
q["subqs"][1]["q"] = q["subqs"][1]["q"].replace("（下列數據）", "").strip()

# ---------- 2026 3(a) ----------
q = D["2026"]["lq_2026_q3_a"]
s = q["stem"]
i1 = s.find("\n\n為探究溫度和相對濕度"); i2 = s.find("\n\nAspergillus oryzae 是")
assert 0 < i1 < i2
q["stem"] = s[:i1].strip()
q["subqs"][2]["q"] = s[i1+2:i2].strip()
q["subqs"][5]["q"] = s[i2+2:].strip()

# ---------- 2026 4(a) ----------
q = D["2026"]["lq_2026_q4_a"]
s = q["stem"]
i1 = s.find("\n\n(i) 將以上質粒 A"); i2 = s.find("\n\n(ii) 基因改造的棉花植株"); i3 = s.find("\n\n質粒 A 的基因 X 編碼酶 X")
assert 0 < i1 < i2 < i3
para2 = s[i2+5:i3].strip() + "\n\n" + s[i3+2:].strip()
q["stem"] = s[:i1].strip()
q["subqs"].insert(1, {"no": "ii", "level": 1, "q": para2, "marks": None})

# ---------- 2026 4(b) ----------
q = D["2026"]["lq_2026_q4_b"]
s = q["stem"]
i1 = s.find("\n\n小美重新設計引物的序列")
i2 = s.find("\n\n基因突變 M 能在")
i3 = s.find("\n\n下圖顯示，使用重新設計的引物")
assert 0 < i1 < i2 < i3
q["stem"] = s[:i1].strip()
q["subqs"][1]["q"] = s[i1+2:i2].strip()
q["subqs"][4]["q"] = s[i2+2:i3].strip()
q["subqs"][7]["q"] = s[i3+2:].strip() + "\n" + q["subqs"][7]["q"]

# 重新計算 marksTotal 保證一致
for y in D:
    L = list(D[y].values())
    for q in L:
        q["marksTotal"] = sum(s["marks"] for s in q["subqs"] if s.get("marks"))
    json.dump(L, open(BASE + "lq2_%s.json" % y, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(y, len(L), sum(q["marksTotal"] for q in L), [q["marksTotal"] for q in L])
