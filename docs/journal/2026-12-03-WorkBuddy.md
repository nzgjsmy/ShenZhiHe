# 2026-12-03 WorkBuddy 工作日誌

## V0.26.1.1 · 修 2015 Q3 題圖錯掛

### 問題
用戶截圖指出：2015 Q3 題乾是「下圖顯示溫度對酶活性的影響」，但配圖顯示顯微鏡與「清晰的影像？」，
實際上是 Q1 的圖。定位：`data/bio/_pastpaper.json` 的 `pp_2015_q3.img = img/pp/2015/f03.webp`，
該檔案內容確為 Q1 顯微鏡圖。

### 修法
- 不改 `_pastpaper.json`。`img` 是受保護欄位，且本題路徑本身正確，錯的是檔案內容。
- 由 2015 DSE 生物卷一中文原卷 PDF 第 2 頁重裁 Q3 曲線圖，保留完整座標軸、0–60 刻度與曲線。
- 覆寫 `site/img/pp/2015/f03.webp`；輸出 1150×800 RGB WebP（quality 90）。

### 版本
用戶裁定 **V0.26.1.1**：單張題圖糾錯，按位元組級小改動遞增。已改 `site/version.json`。

### 並發處理
`git fetch` 後發現 source 與 main 都被 12-01／12-02 科研時事自動部署超前 2 個 commit。
- source：stash 本機兩檔修改 → `git rebase origin/source` → `stash pop`。
- 部署包：`git merge --ff-only origin/main`。
- rebase 後重新 `build.py`，確保最新 `_news.json`（7 條）進入本次產物。

### 驗證
- `python site/build.py`：18 項輸出全綠，站名 V0.26.1.1。
- `python scripts/verify_build.py`：18/18 通過。
- `python scripts/guard_data.py`：0 題改動，題庫守門員通過。
- `NO_WIPE=1 python site/prep_ghpages.py`：img/ 2570 張，PWA 資源 10 個。
