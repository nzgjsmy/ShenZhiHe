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

## V0.26.1.2 · 2015 Q11／Q12／Q15 只保留圖本身

### 問題
用戶要求：Q11／Q12 只要共用的實驗裝置圖；Q15 只要胸腔在呼吸階段 P／Q 的示意圖。
原圖 `f11.webp`／`f12.webp` 都混入 Q11／Q12 題幹與選項；`f15.webp` 混入題幹與選項。

### 修法
- 同樣不碰 `_pastpaper.json`；只改 3 個 WebP：
  - `site/img/pp/2015/f11.webp` = `site/img/pp/2015/f12.webp`：原卷 PDF 第 4 頁的共用實驗裝置圖，含「裝置 A／B、漏斗、塞子、玻璃瓶、盆栽、吸收二氧化碳的化學品、阻隔光線的盒」標註，2000×980。
  - `site/img/pp/2015/f15.webp`：原卷 PDF 第 5 頁的胸腔 P／Q 兩階段圖，含「肋、肺、橫膈膜」標註，1725×950。
- 兩題共用圖各自存一份，不改 `img` 指向。

### 版本
用戶裁定 **V0.26.1.2**：延續 V0.26.1.x 題圖糾錯線。

### 驗證
- `python site/build.py`：18 項全綠，站名 V0.26.1.2。
- `python scripts/verify_build.py`：18/18。
- `python scripts/guard_data.py`：0 題改動。
