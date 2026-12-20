# 2026-12-20 · 物理卷一乙部 2017–2025 全補（V0.26.3.25）

## 發現的數據問題（OCR 漏題／分題錯位）
| 年 | 原狀 | 修正後（題數·分值） |
|---|---|---|
| 2017 | Q1=12、Q2 缺失（其實 q01p3 就是 Q2） | Q1 7（p23–24）、Q2 5（p25）…共 10 題 84 |
| 2018 | Q9=20（含 Q10）、q09p3/p4 其實是 Q10 | Q9 12（p38–39）、Q10 8（p40–41） |
| 2020 | 缺 Q6、Q9（q05p2/q08p3–4） | Q5 8、Q6 6、Q8 11、Q9 8 |
| 2024 | 缺 Q7（q06p2/p3）、Q6=11 | Q6 5、Q7 6 → 13 題 84 |
- 2019 Q10 附帶 2 張卷二代答簿頁（q10p2/p3）已刪。
- 各年分值重新求和＝84；卷一乙部 **143 題**（原 138）。

## 寫作
- `scratch/physpp/p1_<年>.md`（@@ n）、`apply_p1_guide.py <年>` 寫 `_lq_p1.json`（只動 guide／guideSrc／guideKind）。
- 逐題：OCR 文字＋按需 ViewImage 讀圖（透鏡方格、I–V 圖、應變片圖、駐波圖、示波器讀數等）。
- 92 題寫完 ⇒ 卷一乙部 143/143、卷二 56/56，LQ 199/199。

## 校驗與部署
- `phys_lq_dataset.py` 重建；build 8.59 MB；verify 17 項全綠；guard 0。
- V0.26.3.25（用戶裁定）；部署 `c06ef7a`。

---

## V0.26.3.26 · LaTeX 渲染修復 + 分值標註糾正

### 問題
1. mdLite `tex2html` 只認 `\frac/\dfrac/\tfrac`、`\text`、`\left/\right`、`\ce` 與 TEX_SYM 那 20 來個符號；題解裡 `\sqrt`(82)、`\Rightarrow`(104)、`\propto`(43)、`^\circ`、`\phi`、`\varepsilon`、`\Phi`、`\log_2`、`\frac12` 等全部原樣外露。
2. 8 道題的小題分值標題之和 ≠ 題分：2018 Q8、2020 Q6、2022 Q2、2022 Q6、2023 Q2、2023 Q5、2023 Q8、2012 Q10。

### 做法
- `scratch/physpp/fix_tex_guides.py`：符號→Unicode、`\sqrt{X}`→`√(X)`、balanced 花括號正規化 `\frac`、`dot/bar/vec` 用組合字元、`^\circ`→°、命令與後續字母間補空格（避免 `\mu\text{Ci}` 剝 text 後變 `\muCi` 失敗）。
- 對 `data/phys/_lq_p1.json`、`data/phys/_lq.json` 與 `scratch/physpp/p1_*.md`、`p2_*.md` 同步轉換。
- 用 Python 模擬 `tex2html` 掃所有 `$…$` / `$$…$$`，反斜杠殘留 0。
- 分值：照原卷 OCR/圖修正（2018 Q8 b(ii)=2、2020 Q6 b(i)(ii) 併計 3、2022 Q6 a=1、2023 Q2 a=2、2023 Q5 b(iii)=2、2023 Q8 d(i)=2）；2022 Q2 補 (a)(ii)(I)「N、Ek 與 A 相等」m_B=m_A/5、原 (a)(ii) 改 (II)；2012 Q10 整題重寫為 7 分實驗設計。
- 驗證：build 8.58 MB → verify 17 綠 → guard 0 → V0.26.3.26 → 部署 `4ae0698`。
- 追加：MC 題解（`_pastpaper.json` 354 題 explanation）也同樣 LaTeX 轉換（{\rm}/{\bf} 剝殼、\mathrm 剝殼、空 {} 剝除、\log_{10}→log₁₀、\odot→⊙、\ell→ℓ、\mum→μm、\ddot/\overline/\binom/\pmod/\arcsin/\cdotCOP 等）；全量模擬渲染殘留 0；只改 explanation 欄，guard_data 綠；重新部署 `2bb9a96`。

---

## V0.26.3.27 · 物理 MC 課題粗分重做

- 舊：`phys_mc_dataset.py` 用 OCR 題面關鍵詞 `classify()`，zz 77 題、大量誤判。
- 新：`scratch/physpp/mc_topic_apply.py` —— 對每題 `explanation` 用強特徵詞詞表（STRONG，30 個核心課題）評分取最高，無命中→zz，另加人工 FIX 表（38 條，兩輪各抽 25 題後修正）。
- 結果：卷一 468 題全部有課題、zz=0；改動 305 題；卷二 448 題（astro/atomic/energy/med）不變。
- 重建提醒已寫進 `phys_mc_dataset.py` 檔頭。
- 驗證：build 8.56 MB、verify 17 綠、guard 0；V0.26.3.27，部署 `204a99e`。
