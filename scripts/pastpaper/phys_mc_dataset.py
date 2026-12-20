# -*- coding: utf-8 -*-
"""把物理 MC 的裁圖記錄 + 答案表 + 題解合併成 data/phys/_pastpaper.json。

資料形狀與生物／化學一致（前端 ppCard 直接可用）：
  years[year] = [{id, year, qnum, paper, part, topic, pct, answer,
                  qImg, qImgNote, explanation, explSource, page}]
  卷一 MC：qnum = 1–36、paper = 1
  卷二 MC：qnum = "1.3"（部.題）、paper = 2、part = "Q1"–"Q4"

答案表另存：
  answers[year][qnum] = {ans, pct}          卷一（前端「答案表」用這個）
  answersP2[year][part][n] = {ans, pct}     卷二

用法：
  python scripts/pastpaper/phys_mc_dataset.py            # 全部年份
  python scripts/pastpaper/phys_mc_dataset.py 2012

⚠️ 跑完此腳本後要再跑 `python scratch/physpp/mc_topic_apply.py --apply`：
  本腳本內以 OCR 文字計分的 classify() 很粗（zz 77 題、大量誤判）；
  2026-12-20 起 topic 以題解文字的強特徵詞分類為準（卷一 468 題，無 zz）。
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WORK = os.path.join(ROOT, "scratch", "physpp")
OUT = os.path.join(ROOT, "data", "phys", "_pastpaper.json")

# 課題關鍵詞（OCR 文字常有錯字，用寬鬆子串；分數最高者為 topic）
RULES = {
    "heat1": ["温度", "溫度", "溫度計", "比熱", "熱容", "熱容量"],
    "heat2": ["內能", "熔點", "沸點", "沸騰", "熔化", "凝固", "潛熱", "汽化", "物態"],
    "heat3": ["傳導", "對流", "輻射", "傳熱", "保溫", "隔熱"],
    "heat4": ["壓強", "压强", "玻意耳", "查理", "理想氣體", "理想氯體", "氣體定律"],
    "heat5": ["分子運動", "分子隨", "擴散", "布朗"],
    "mech1": ["米尺", "游標卡尺", "卡尺", "螺旋測微", "秒錶", "量度時間", "時間間隔"],
    "mech2": ["速率", "加速度", "位移-時間", "速度-時間", "勻速", "直線運動"],
    "mech3": ["牛頓", "慣性", "摩擦力", "淨力", "作用力"],
    "mech4": ["合力", "分力", "向量", "平行四邊形", "夾角", "兩力", "力的合成"],
    "mech5": ["力矩", "重心", "轉動", "傾倒", "鉸", "跳板", "支點", "槓桿"],
    "mech6": ["功與", "功率", "能量守恆", "效率", "動能", "勢能", "機械能"],
    "mech7": ["動量", "碰撞", "衝量", "反衝"],
    "mech8": ["拋體", "拋出", "水平飛行", "投射", "自由落體"],
    "mech9": ["圓周", "向心", "角速度", "轉速"],
    "mech10": ["萬有引力", "衛星", "重力加速度", "軌道", "行星"],
    "wave1": ["反射", "平面鏡", "鏡像", "凹鏡", "凸鏡"],
    "wave2": ["折射", "全內反射", "全反射", "光纖", "臨界角", "棱鏡", "稜鏡"],
    "wave3": ["透鏡", "焦距", "成像", "放大率", "虛像", "實像"],
    "wave4": ["波長", "頻率", "波速", "橫波", "波形", "週期", "弦線", "駐波", "波腹", "節點"],
    "wave5": ["衍射", "繞射", "干涉", "駐波", "駐波", "都卜勒", "節點", "波腹"],
    "wave6": ["電磁波", "偏振", "光譜", "紅外", "紫外", "微波"],
    "wave7": ["縱波", "聲波", "聲音", "音調", "音品", "超聲波", "分貝", "響度", "聲強"],
    "elec1": ["電荷", "電場", "靜電", "電力線", "感應起電"],
    "elec2": ["電阻", "電路", "電流", "電壓", "並聯", "串聯", "伏特"],
    "elec3": ["電功率", "千瓦時", "市電", "電能", "保險絲", "電費", "電熨斗", "短路", "活線", "地線"],
    "elec4": ["磁場", "磁力", "電動機", "線圈", "磁通"],
    "elec5": ["感應", "發電機", "變壓器", "楞次", "感生", "金圈", "金屬框", "磁場區域", "渦流"],
    "elec6": ["交流電", "交流", "輸電", "變壓", "有效值", "峰值"],
    "nuclear1": ["放射", "半衰期", "輻射", "放射性", "活度", "蓋革"],
    "nuclear2": ["原子結構", "衰變", "同位素", "α", "β", "γ", "原子序"],
    "nuclear3": ["核能", "核反應", "裂變", "聚變", "核電", "質量虧損"],
    "astro": ["太空", "衛星", "恆星", "星等", "視差", "宇宙", "行星", "軌道", "無重"],
    "atomic": ["能級", "能階", "光電", "光子", "玻爾", "德布羅意", "原子模型",
               "氫原子", "光譜線", "納米"],
    "energy": ["能源", "燈泡", "U-值", "熱泵", "太陽能", "冷氣", "空調", "發光效率"],
    "med": ["超聲波", "X-射線", "X射線", "透鏡", "眼睛", "近視", "遠視", "聽覺",
            "骨", "衰減"],
}

P2_TOPIC = {1: "astro", 2: "atomic", 3: "energy", 4: "med"}


def classify(text, paper, part=None):
    if paper == 2:
        return P2_TOPIC.get(part or 0, "zz")
    t = text or ""
    best, bs = "zz", 0
    for k, kws in RULES.items():
        if k in ("astro", "atomic", "energy", "med"):
            continue
        s = sum(1 for w in kws if w in t)
        if s > bs:
            best, bs = k, s
    return best


def main():
    years = sys.argv[1:] or ["2012", "2013", "2014", "2015", "2016", "2017", "2018",
                             "2019", "2020", "2021", "2022", "2023", "2024", "2025"]
    doc = {
        "id": "_pastpaper",
        "title": "DSE 物理歷屆真題（選擇題）",
        "description": ("DSE 物理科選擇題：卷一甲部 36 題，另收卷二各部（天文／原子世界／"
                        "能量／醫學物理）每部 8 道選擇題。題目以原卷圖呈現，公式與圖形零失真；"
                        "答案與答對率取自各年《評卷參考》。"
                        "課題分類先按題面關鍵詞自動粗分，仍待逐題人工校對。"),
        "years": {},
        "answers": {},
        "answersP2": {},
    }
    if os.path.exists(OUT):
        old = json.load(open(OUT, encoding="utf-8"))
        doc["years"] = old.get("years", {})
        doc["answers"] = old.get("answers", {})
        doc["answersP2"] = old.get("answersP2", {})

    PATCH = json.load(open(os.path.join(WORK, "answers_patch.json"), encoding="utf-8")) \
        if os.path.exists(os.path.join(WORK, "answers_patch.json")) else {}
    for y in years:
        cpath = os.path.join(WORK, "crops_%s.json" % y)
        if not os.path.exists(cpath):
            print("!! 缺 %s 的裁圖記錄，先跑 phys_mc_build.py" % y)
            continue
        crops = json.load(open(cpath, encoding="utf-8"))
        ans = json.load(open(os.path.join(WORK, "answers_%s.json" % y), encoding="utf-8")) \
            if os.path.exists(os.path.join(WORK, "answers_%s.json" % y)) else {}
        ans2p = os.path.join(WORK, "answers_%s_p2.json" % y)
        ans2 = json.load(open(ans2p, encoding="utf-8")) if os.path.exists(ans2p) else {}
        # 手工補錄（OCR 漏讀的答案、官方刪除題）：answers_patch.json
        for k, v in (PATCH.get(y) or {}).items():
            if "." in k:
                ans2[k] = v
            else:
                ans[k] = v
        expl_p = os.path.join(WORK, "expl_%s.json" % y)
        expl = json.load(open(expl_p, encoding="utf-8")) if os.path.exists(expl_p) else {}

        qs = []
        for r in sorted(crops, key=lambda r: (r["paper"], r["page"], r["qnum"])):
            if r["paper"] == 1:
                n = r["qnum"]
                key = "%02d" % n
                a = ans.get(str(n), {})
                qid = "pp_phys_%s_q%02d" % (y, n)
                topic = classify(r.get("text", ""), 1)
                item = {"id": qid, "year": y, "qnum": n, "paper": 1,
                        "pct": a.get("pct", 0), "answer": a.get("ans", ""),
                        "topic": topic, "q": "",
                        "qImg": r["img"],
                        "qImgNote": "物理題含公式／圖表，這裡顯示原卷該題區域（含 A–D 選項）；作答請點下方字母。",
                        "options": [], "page": r["page"]}
            else:
                part = int(r["part"][1:])
                n = r["qnum"]
                key = "%d.%d" % (part, n)
                a = ans2.get(key, {})
                qid = "pp_phys_%s_p2q%d_%d" % (y, part, n)
                topic = P2_TOPIC.get(part, "zz")
                item = {"id": qid, "year": y, "qnum": key, "paper": 2, "part": r["part"],
                        "pct": a.get("pct", 0), "answer": a.get("ans", ""),
                        "topic": topic, "q": "",
                        "qImg": r["img"],
                        "qImgNote": "卷二（選修部分）選擇題，顯示原卷區域；作答請點下方字母。",
                        "options": [], "page": r["page"]}
            if (a or {}).get("deleted"):
                item["deleted"] = True
            e = expl.get(key)
            if e:
                item["explanation"] = e.get("explanation") or e.get("ex") or ""
                item["explSource"] = e.get("explSource", "self")
                if e.get("quick"):
                    item["quick"] = e["quick"]
            qs.append(item)
        doc["years"][y] = qs
        if ans:
            doc["answers"][y] = {k: {"ans": v["ans"], "pct": v["pct"]} for k, v in ans.items()}
        if ans2:
            bypart = {}
            for k, v in ans2.items():
                p, n = k.split(".")
                bypart.setdefault("Q" + p, {})[n] = {"ans": v["ans"], "pct": v["pct"]}
            doc["answersP2"][y] = bypart
        n1 = sum(1 for q in qs if q["paper"] == 1)
        n2 = len(qs) - n1
        ne = sum(1 for q in qs if q.get("explanation"))
        print("%s: 卷一 %d／36、卷二 %d／32、題解 %d" % (y, n1, n2, ne))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(doc, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    total = sum(len(v) for v in doc["years"].values())
    print("合計 %d 題 → %s" % (total, OUT))


if __name__ == "__main__":
    main()
