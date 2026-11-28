# -*- coding: utf-8 -*-
"""生成 data/<sid>/_cards_dse.json —— 標出「DSE 常考」的知識點小卡片。

為什麼要人工挑選而不是純關鍵詞匹配：
    純字面匹配會同時誤判兩邊 ——
      · 漏： VSEPR、金屬鍵、有機測試這類卡片，題幹根本不會出現這些詞；
      · 誤： 單字關鍵詞（心／酶）在解釋文字裡滿天飛。
    所以「哪張卡算常考」由人工依 DSE 卷一歷屆題庫的課題分佈與高頻考點挑選；
    「這個課題歷屆有幾題」由腳本從 _pastpaper.json 現算，寫進 _cards_dse.json，
    前端 tooltip 顯示的是真實數字（課題口徑），不是編出來的卡片次數。

挑選原則：
    1. 只挑課題 MC 題數 >= 8 的（3 題以下的課題稱不上「常考」）；
    2. 每個課題 1–3 張，取該課題最核心、最常被問到的點；
    3. 卡片 id 必須存在於 _cards.json（腳本會驗）。
改清單 → 改下面的 CURATED → 重跑本腳本。
"""
import io, json, os

CURATED = {
    "bio": [
        # 細胞與生命基礎
        "bio02-c2", "bio02-c3",            # 光學/電子顯微鏡、動植物細胞
        "bio03-c3", "bio03-c4",            # 滲透 vs 主動轉運、高低滲與質壁分離
        "bio04-c1", "bio04-c2",            # 酶的通性、溫度曲線
        "bio05-c5",                        # 食物測試
        # 人體營養與運輸
        "bio06-c2", "bio06-c4",            # 物理/化學消化、小腸吸收
        "bio07-c1", "bio07-c4",            # 氣囊適應、氧轉運
        "bio08-c1", "bio08-c2", "bio08-c4",# 三種血管、心的血流、組織液與淋巴
        # 植物
        "bio09-c1",                        # 葉的氣體交換
        "bio10-c1", "bio10-c2", "bio10-c4",# 蒸騰、蒸騰速率、木質部/韌皮部
        # 生殖生長
        "bio11-c1", "bio11-c3",            # 有絲四期、有絲 vs 減數
        "bio12-c1",                        # 蟲媒 vs 風媒
        "bio13-c2", "bio13-c3",            # 月經週期、胎盤
        # 協調運動
        "bio15-c1", "bio15-c4",            # 視覺形成、向光性
        "bio16-c2", "bio16-c3",            # 突觸、反射弧
        "bio17-c2", "bio17-c3",            # 關節、拮抗肌
        # 生態
        "bio19-c3", "bio19-c4", "bio19-c5",# 能量流、碳循環、演替
        # 代謝
        "bio20-c1", "bio20-c4",            # 光合作用、限制因素
        "bio21-c1", "bio21-c5",            # 三階段、發酵
        # 健康
        "bio24-c1", "bio24-c3", "bio24-c4",# 非特異防禦、抗體、初次/再次反應
        # 遺傳
        "bio25-c1", "bio25-c3", "bio25-c4",# 分離定律、血型、X 連鎖
        "bio26-c1", "bio26-c4",            # 轉錄、突變
        # 分類與演化
        "bio28-c3", "bio28-c4",            # 六界、二叉式檢索表
        "bio29-c2",                        # 同源構造
    ],
    "chem": [
        "1a-c2", "1a-c5",                  # 物理/化學變化、碳酸鈣循環
        "1b-c2", "1b-c5", "1b-c7",         # 相對原子質量、四種結構、石墨/鑽石
        "1c-c2", "1c-c4", "1c-c6",         # 活性序、摩爾、生鏽
        "2a-c4", "2a-c5", "2a-c6",         # 中和、滴定、pH
        "2b-c2", "2b-c5", "2b-c6",         # 氧化數、電池 vs 電解、放電次序
        "2c-c3", "2c-c4", "2c-c6",         # 分子形狀、極性、沸點
        "3a-c1", "3a-c5", "3a-c6",         # 官能基、烯的檢驗、聚合
        "3b-c1", "3b-c4", "3b-c6",         # 醇氧化、酯水解、有機測試
        "3c-c1", "3c-c4", "3c-c5",         # 焓變、赫斯定律、量熱法
        "4a-c2", "4a-c4",                  # 平均/瞬間速率、四因素
        "4b-c2", "4b-c5", "4b-c6",         # Kc、溫度與催化劑、哈柏法
        "5-c3", "5-c4", "5-c5",            # 第三週期熔點、氧化物酸鹼性、過渡金屬
        "8-c1", "8-c2", "8-c4",            # 焰色、陽離子、分離提純
    ],
}

BASIS = "DSE 卷一 MC 2012–2025（含 PP／SP）"


def topic_counts(sid):
    d = json.load(io.open(os.path.join("data", sid, "_pastpaper.json"), encoding="utf-8"))
    info = {}
    for y, qs in (d.get("years") or {}).items():
        for q in qs:
            t = q.get("topic")
            if not t:
                continue
            e = info.setdefault(t, {"n": 0, "yrs": set()})
            e["n"] += 1
            e["yrs"].add(str(y))
    return {t: {"n": v["n"], "yrs": sorted(v["yrs"])} for t, v in info.items()}


def main():
    for sid, ids in CURATED.items():
        cards = json.load(io.open(os.path.join("data", sid, "_cards.json"), encoding="utf-8"))
        have = {}
        for g in cards["groups"]:
            for c in g["cards"]:
                have[c["id"]] = g["topic"]
        missing = [i for i in ids if i not in have]
        if missing:
            raise SystemExit("%s: 清單裡有 %d 個不存在的卡片 id：%s" % (sid, len(missing), ", ".join(missing)))
        tq = topic_counts(sid)
        thin = [i for i in ids if tq.get(have[i], {}).get("n", 0) < 8]
        if thin:
            print("  warning: %s 這些卡片的課題題數 < 8，請確認：%s" % (sid, ", ".join(thin)))
        out = {
            "sid": sid,
            "basis": BASIS,
            "topicQ": tq,
            "cards": ids,
        }
        p = os.path.join("data", sid, "_cards_dse.json")
        with io.open(p, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print("%s: %d 張常考卡（/ %d）→ %s" % (sid, len(ids), len(have), p))


if __name__ == "__main__":
    main()
