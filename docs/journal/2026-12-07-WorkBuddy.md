# 2026-12-07 WorkBuddy 工作日誌

## V0.26.1.3 · Q25 題圖＋物理公式糾錯

### 問題 1：2015 Q25 題圖錯用 Q24 圖
用戶指出 Q25 題乾「下面的相片顯示結構 2 的橫切面」卻配了花朵結構圖（與 Q24 相同）。
定位：`site/img/pp/2015/f25.webp` 內容是花結構示意圖，不是花藥橫切面照片。

### 修法 1
- 不改 `_pastpaper.json`；`img` 是受保護欄位，且路徑正確，錯的是檔案內容。
- 由 2015 生物卷一中文原卷 PDF 第 8 頁，裁出結構 2 的花藥橫切面顯微照片，保留 Y 標註，exclude 題幹／題號／選項。
- 覆寫 `f25.webp`，輸出 1170×780 WebP（quality 90）。Q24 的 `f24.webp` 不變。

### 問題 2：物理公式表兩條公式多寫 ε_r
用戶對比截圖：神智核 D 組公式顯示
`F = Q₁Q₂/(4πε₀ε_r r²)`、`E = Q/(4πε₀ε_r r²)`，
但提供的公式表是 `F = Q₁Q₂/(4πε₀r²)`、`E = Q/(4πε₀r²)`。

### 修法 2
- 改 `extras/phys/formulas.json` D 組兩條 `f` 欄，刪去 `ε_r`。
- 順手把「庫侖定律」正名為「庫倫定律」，與 `data/phys/elec1.json` 及原卷用字一致。
- 其餘公式、分組、順序未動。

### 版本
用戶裁定 **V0.26.1.3**：延續 V0.26.1.x 題圖／內容小糾錯線。

### 並發處理
`git fetch` 後 source／main 均被 12-03～12-07 科研時事自動部署超前 5 個 commit。
- source：stash 本機兩檔修改 → `git rebase origin/source` → `stash pop`。
- 部署包：`git merge --ff-only origin/main`。
- rebase 後重建，確保最新 `_news.json` 進入本次產物。

### 驗證
- `python site/build.py`：18 項全綠，站名 V0.26.1.3。
- `python scripts/verify_build.py`：18/18。
- `python scripts/guard_data.py`：0 題改動。
