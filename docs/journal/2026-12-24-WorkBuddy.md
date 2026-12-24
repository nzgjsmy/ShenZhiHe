# 2026-12-24 WorkBuddy 工作日志

## 生物 DSE 真题 2023–2026 补录 · 第 1 轮（进行中，未交付）

用户把 `D:/past paper/9. 生物/` 下 2023–2026 四年的 PDF 交来，要求生物分区 DSE 真题加上这四年
（用户选：**MC + 卷一乙部 LQ + 卷二 LQ 全套、题解全部写**）。

### 本轮完成（全部在 `scratch/_bio2326/`，未动正式数据）

- 环境：装 `pymupdf`、`rapidocr_onnxruntime`、`opencc-python-reimplemented`（原 env 只有 pillow）。
- OCR：`ocr_all.py` 渲染 200dpi + OCR 了 2024P1A / 2025P1A / 2026Full / 2023MS / 2023CP / 2024MSCP / 2025MS / 2025CP。
  2023 卷一甲部用已有的 `scratch/_pp_pages/2023A`。
- 答案表（读图人工录）：`answers.json`（4 年各 36 题 answer+pct）。要点：2023 答案表在 `2023 MS.pdf` p1，
  2024 在 `2024 MS+CP.pdf` p1，2025 在 `2025 MS.pdf` p1，2026 在 `2026 Full.pdf` **p54**。
- MC 转写：`mc_2023.md` … `mc_2026.md`（144 题，读 200dpi 页图人工转写，繁体；表格转 markdown，表头统一
  `**欄位：** a / b / c`）。选项为图者统一写「如圖 A–D」+ `optImg`。
- 结构化：`md2json.py` → `mc_<年>.json`（144 题 × 4 选项；答案已与官方表逐题核对，修正 2025 Q15/19/33/34、
  2026 Q9/28/32 共 7 处转写时的答案误记）。
- 裁图：`crop.py`（人工 bbox，表在脚本里）→ `site/img/pp/2023..2026/` 61 张 webp（fNN 插图 / oNN 选项图；
  2025 p11 倒置需 rotate；2025 f25、2026 f08 为双图纵拼）。
- 草稿总装：`assemble.py` → `mc_draft.json`（144 条，含 topic（bio02–bio29 口径）、img/optImg、page；
  `explanation` 空）。
- 进度与坑写在 `scratch/_bio2326/README.md`。

### 尚未做

- 144 条 `explanation` 题解（未写）。
- 部分裁图可能带少量页边文字，需目检微调 bbox。
- 未写入 `data/bio/_pastpaper.json`、未改 `_mc_answers.json`、未 build/部署。
- 卷一乙部 LQ 2023–2026（`_lq_p1.json`）、卷二 LQ 2024–2026（`_lq.json`）完全未开始。

### 同日下午：完成并上线（V0.26.4.0）

- 用户选 A：按「题解 → 写入 → 验证 → 乙部 LQ → 卷二 LQ」推进；本轮先交付 144 题。
- 题解 144 条写完：`scratch/_bio2326/expl_2023..2026.json`（逐选项分析）。
- 写入：`data/bio/_pastpaper.json` 加 2023/2024/2025/2026（各 36 题）；`data/bio/_mc_answers.json` 加 4 年；
  `years` 现 17 份卷 611 题。给共用题干组补「**（共用上述第 N 至 M 題的指引及圖）**」前缀（如 2023 Q2/Q3、2025 Q13/Q14 等）。
- 检查：`guard_data.py` 611 题 0 改、新增 144；`build.py` → `verify_build.py` 17 项全绿；新图 61 张引用 0 缺失。
- 版本号由用户裁定 **V0.26.4.0**；随后 prep_ghpages → 同步部署包 → push → 验收。
- **未做**：卷一乙部 LQ 2023–2026、卷二 LQ 2024–2026。

## 同日下午（第二轮）· 卷一乙部 LQ 2023–2026（V0.26.4.1）

- 用户指令：先做卷一乙部 LQ 2023–2026。
- 原卷：2023 用 `scratch/_pp_pages/2023B`（20 页，p2–18 有題）；2024P1B 20 頁、2025P1B 19 頁（p11 倒置已轉正）；2026 用 `2026 Full.pdf` p20–37。
- 转写＋题解：43 題（11/11/11/10），157 小題；`scratch/_bio2326/lq1_2023..2026.json`（脚本 `mk_lq_2024.py` / `mk_lq_2025.py` / `mk_lq_2026.py`，2023 直接在 shell 生成）。
- 分值：2023/2024/2026 各 84 分，2025 為 79 分（照原卷分數標示，未見漏題）。
- 页图：78 张 1000px webp → `site/img/lq1/2023..2026/`（lq1 613 张）。
- 合并 `data/bio/_lq_p1.json`（17 年份、185 題、591 小題）→ build 8.83 MB → verify 17/17 → guard 611 題 0 改 → prep_ghpages（img 3932）→ 部署包 → 上线 V0.26.4.1。
- 未做：卷二 LQ 2024–2026。

## 同日下午（第三轮）· 卷二 LQ 2024–2026（V0.26.4.2）

- 用户：「开始吧」→ 做卷二 LQ 2024–2026（3 年 × 8 半題）。
- 原卷：2024 P2.pdf（11 頁，p2–11 題）、2025 P2.pdf（11 頁）、2026 Full.pdf（p39 封面、p40–53 題、p64–71 評卷參考）。
- OCR：2024P2、2025P2（scratch/_bio2326/pages/）；2026Full 已有。
- 生成：`scratch/_bio2326/mk_lq2_2024.py`／`mk_lq2_2025.py`／`mk_lq2_2026.py` → lq2_<年>.json；`fix_lq2_meta.py` 把 stem 與子題分工重排（先把全部資料放 stem，後來把各小題的前導段拆回去，並補 6(a)(ii) 的 wrapper）。
- 題解：24 題 guide 全寫，依官方評卷參考（2024／2025 CSV OCR＋圖，2026 p64–71 評卷參考）。
- 分值：2024 (9,11,9,11,10,10,11,9)、2025 (11,9,10,10,11,9,10,10)、2026 (10,10,10,10,12,8,10,10)，各年 80 分。
- 頁圖 34 張 → `site/img/lq/2024..2026/`（1000px webp）；lq 全 154 張。
- 合併 `data/bio/_lq.json`（17 年 134 題）→ build → verify 17/17 → guard 611 題 0 改 → prep_ghpages（img 3966）→ 部署包 → 上線 V0.26.4.2。
- 未做：points／pointRel（自動評分用）尚未補；生物 2023–2026 全套（MC＋卷一 LQ＋卷二 LQ）現已齊。

## 同日（第四轮）· 卷二 LQ 2024–2026 补逐小问得分点（V0.26.4.3）

- 用户：「2024–2026 的逐小问得分点补上」。
- 读 2024/2025/2026 三份 lq2 草稿（scratch/_bio2326）逐题 guide，按 2023 年 points 写法（候选词数组 + pointRel）为 106 个有分小问写 240 个得分点。
- 脚本 `scratch/_bio2326/add_points_lq2.py`：PTS 字典（(qid,index) → (points, rel)）＋ lqNorm 复刻验证（候选词归一化后≥2 字、pointRel 平行且取值合法、marks>0 必有 points、wrapper 无 points）。
- 干跑修 3 处：删 1 字候选「瘦」→「瘦弱」；公式题补无「減去」写法候选；补「物種多樣性降低/增加」等变体。
- 结果：106/106 有分小问、240 点（= 80 分/年 ×3）、1897 候选词；回写草稿并合并 `data/bio/_lq.json`。
- 构建：version V0.26.4.3 → build.py 8.96 MB → verify 17/17 → guard 611 题 0 改动 → prep_ghpages → 部署包 → 上线。
