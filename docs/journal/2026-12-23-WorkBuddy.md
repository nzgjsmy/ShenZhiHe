# 2026-12-23 WorkBuddy 工作日志

## V0.26.3.28 · 生物 DSE 真題庫 LQ 增加「按課題」（By topic）

用戶需求：生物分區的 DSE 真題庫，LQ 部分也像 MC 一樣加上 By topic。

### 1. 課題標註（252 題）

- 兩份 LQ 資料原本都有空的 `chapter` 欄，沒有 `topic`：
  - `data/bio/_lq.json`（卷二，14 年 110 題）
  - `data/bio/_lq_p1.json`（卷一乙部，13 年 142 題，含 PP）
- 沿用 MC 的 **bio02–bio29（27 課題）** 口徑（不引入 bio30／32–36，保持與 MC chips 一致）。
- 方法：`scratch/bio_lq_topic_tag.py` 用 27 課題的繁簡兼容加權特征詞（強 3／中 1.5／弱 0.7，guide 首行額外加分）粗分 → 輸出 `scratch/bio_lq_topic_proposal.json` → **逐題 reading stem／subqs／guide 首段人工複核** → 59 條人工修正存 `scratch/bio_lq_topic_override.json` → `--apply` 只新增 `topic` 欄。
- 事後用 `git show HEAD:<file>` 對比：除 `topic` 外所有字段與題數完全一致。
- 分佈：
  - 卷二：bio19 生態系 26、bio27 生物工程 22、bio23 傳染病與疾病的預防 19、bio18 體內平衡 13、bio21 呼吸作用 7、bio13 人的生殖 5、bio08 人體內物質的轉運 4…（符合卷二四部制：人體生理／應用生態／微生物與人類／生物工程）
  - 卷一乙部：bio19 17、bio25 基礎遺傳學 10、bio08 7、bio11 7、bio24 7、bio20 6、bio29 6…（覆蓋 26 課題，無 bio27）

### 2. 前端（`site/template.html`）

- `viewLQ()` 增加 `LQ_VIEW='year'|'topic'`、`LQ_TOPIC`（預設維持按年份，不打亂舊習慣）。
- 頂部 quick 按鈕「📅 按年份」「🏷️ 按課題」，與 MC 的「🏷️ 按話題／📅 按年份」同款。
- 按課題視圖：課題 chips（全部課題 + `ppChLab()` 標籤 + 題數）、按課題分組（每組標題顯示「N 道大題 · M 分」、預設 3 題 + 「展開全部 N 題」→ `lqSetTopic(k)` 只看該課題全部題）。
- 每張 LQ 卡頂部加 `.lq-topic` 課題標籤（用 `--accent`／`--accent-soft`／`color-mix`，兼容深色模式）；沒有 topic 的科目（化學／物理 LQ）不顯示空分組，提示改用按年份。
- `lqSetPaper()` 同時重置 `LQ_TOPIC`，避免跨卷殘留。
- 順手修深色模式 `.quick button.on` 的 `color:#fff` → `var(--on-accent)`（深色 `--accent:#2dd4bf` 亮青底配白字對比度不足，屬既有踩坑）。

### 3. 驗證與交付

- `python site/build.py`（V0.26.3.28，8.56 MB）→ `verify_build.py` 17 項全綠 → `guard_data.py` 467 題零改動 → `NO_WIPE=1 python site/prep_ghpages.py`。
- Node `--check` 校驗主內聯 JS 語法通過（build.py 找不到 node 會跳過此步）。
- 瀏覽器實測：生物卷一／卷二「按課題」切換、課題 chips、單課題篩選、卡片課題標籤、深色模式對比度全部正常。
- 部署前 `git fetch` 發現遠端有 2 筆科研時事自動提交（`fc48307`），先 `git merge origin/source` 再重建，避免回退線上新聞。
- 版本號由用戶裁定 **V0.26.3.28**。
