# 2023–2026 生物真题补录 · 进度与流水线

> 状态（2026-12-24）：**草稿阶段，尚未写入 `data/bio/_pastpaper.json`，尚未构建/部署**。

## 源文件

| 年份 | 卷一甲部（MC） | 卷一乙部（LQ） | 卷二（LQ） | 答案/评卷参考 |
|---|---|---|---|---|
| 2023 | `2023 P1.pdf` p1–11（已 OCR 在 `scratch/_pp_pages/2023A`） | `2023 P1.pdf` p12–29（`_pp_pages/2023B` 已有 20 页 OCR） | `2023 P2.pdf`（10 页；**2023 卷二台账已有**，无需补） | `2023 MS.pdf` p1 答案表（含答對百分率）；p3+ 卷二评卷参考 |
| 2024 | `2024 P1A.pdf`（11 页） | `2024 P1B.pdf`（20 页） | `2024 P2.pdf`（11 页） | `2024 MS+CP.pdf` p1 答案表；33 页含评卷参考+考生表现 |
| 2025 | `2025 P1A.pdf`（15 页，**p11 倒置需 rotate 180**） | `2025 P1B.pdf`（19 页） | `2025 P2.pdf`（11 页） | `2025 MS.pdf` p1 答案表；`2025 CP.pdf` |
| 2026 | `2026 Full.pdf` p4–18（p4 封面，p5 起 Q1） | 同文件 p19–38 | 同文件 p39–53 | 同文件 **p54** 甲部答案表；p55+ 评卷参考；p72+ 考生表现 |

（`2024.pdf`＝P1A+P1B+P2+MSCP 合集 75 页；`2025.pdf`＝P1A+P1B+P2+MS+CP 合集 75 页，不用重复 OCR。）

## 已完成

1. **渲染 + OCR**（200 dpi）：`scratch/_bio2326/pages/<key>/pNNN.png + ocr.json`（2024P1A、2025P1A、2026Full、2023MS、2023CP、2024MSCP、2025MS、2025CP）。`ocr_all.py` 可续跑其它 PDF（2024P1B/P2、2025P1B/P2、2023P2）。
2. **答案与答对率**：`answers.json`（2023/2024/2025/2026 各 36 题，答案+official %）——读 MS 首页答案表人工录入。
3. **MC 题干/选项转写**：`mc_2023.md` / `mc_2024.md` / `mc_2025.md` / `mc_2026.md`（人工读 200dpi 页图转写，繁体，表格已转 Markdown，选项表头统一成 `**欄位：** …`）。
4. **结构化**：`md2json.py` → `mc_<年>.json`（144 题，各 4 选项，答案与官方表一致）。
5. **配图裁切**：`site/img/pp/2023..2026/`（61 张：fNN 插图 / oNN 选项图；2025 f25、2026 f08 为两图纵拼；2025 p11 已 rotate 180）。`crop.py` 里是全量 bbox，可微调重裁。
6. **草稿总装**：`assemble.py` → `mc_draft.json`（144 条：id/year/qnum/pct/topic/q/options/answer/img/optImg/page；`explanation` 为空待写）。

## 待完成

- [ ] **144 条题解**（`explanation`，风格同现有 467 题，400–600 字；草稿 `explanation=""`）。
- [ ] 看图复核：部分裁图边缘可能带少量页边文字（抽查 crops_all.png），必要时调 `crop.py` bbox 重裁。
- [ ] 写入 `data/bio/_pastpaper.json`（`years` 新增 2023–2026；同时 `_mc_answers.json` 也加 4 年）。
- [ ] 卷一乙部 LQ 2023–2026 → `data/bio/_lq_p1.json`（4 年 × ~11 题；需裁页图 `site/img/lq/...`、subqs/marks、guide、topic）。
- [ ] 卷二 LQ 2024–2026 → `data/bio/_lq.json`（3 年 × 8 题）。
- [ ] `python site/build.py` → `verify_build.py` → `guard_data.py`；问用户版本号 → 部署。

## 关键坑

- 2023 卷是纯图片扫描（文字层是坏的 OCR 乱码，别用 `get_text()`）。
- 2025 P1A p11 整页倒置（rotate 180 才正）；2025 P1A 其它页正常。
- 生物 MC 答案：2023 1C 2D 3A 4A 5C 6D …（全表在 `answers.json`）；读答案表时要区分「答案」列与「%」列，OCR 识别不到答案字母只能读图。
- 2026 Full 的卷一甲部从 **p5** 开始（p4 是封面）。
- `guard_data.py` 以 git HEAD 对比，新增题不影响；改已有题会报。
