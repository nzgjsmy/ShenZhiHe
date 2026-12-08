# 2026-12-09 WorkBuddy 工作日誌

## V0.26.2 · 化學答案表＋題號答案模式

### 需求
用戶參考生物「DSE 卷一 MC 答案與得分率」卡，要求化學也有同等資料；
並希望在化學「按年份」頁點題號時能把題號切成答案 A/B/C/D。

### 確認後的交互
使用者選擇「答案模式開關」方案：
- 平時點題號仍跳到該題（保留原有導航）。
- 開啟「👁 答案模式」後，點題號只在題號 ↔ ABCD 間切換，不再跳題。
- 開關只對化學顯示，避免影響生物／數學既有操作流程。
- 答案表形式：站內答案表頁 + 生物式 HTML/XLSX 下載卡，兩者都要。

### 實作
1. 站內答案表
   - 新增 `extras/chem/answerkey.json`（type=answerkey，order=3）。
   - `viewAnswerKey()` 直接讀 `SUB._pastpaper.years`，與題庫同源，不另存答案副本。
   - 覆蓋 2012–2025 + PP + SP，共 16 份卷 575 題；PP/SP 無官方答對率，只顯示答案。
2. 生物式補充檔案
   - 新增 `scripts/gen_chem_answers.py`：讀 `data/chem/_pastpaper.json`，生成 HTML 與 XLSX。
   - 新增 `data/chem/_mc_answers_template.html`（由生物模板改寫 subjects/說明）。
   - 新增 `extras/chem/dse_chem_mc_answers.json`（type=files，order=4），腳本自动回寫檔案大小。
   - XLSX 用標準庫 `zipfile` 寫 5 個工作表：概覽／逐年明細／答案矩陣／最難題目／答案分佈，
     不依賴 openpyxl（本機目前沒有該套件）。
3. 部署補充檔案
   - `site/prep_ghpages.py` 的 `copy_extra_files()` 原本只抄 `extras/bio/*.html|xlsx|pdf|zip`，
     改為遍歷 `extras/*`，否則化學檔案不會進 `gh-pages/files/`。
4. 題號答案模式
   - `site/template.html` 新增 `PP_ANS_MODE`、答案模式開關、題號格 `data-year/data-q/data-ans/data-show`。
   - `ppCellClick()`：答案模式開時切換顯示文字；關時呼叫原 `ppOpenYearQ()`。
   - `ppToggleAnsMode()`：一次切換全部題號格文字與標題，不重繪整頁，避免在「按年份」视图被送回「按話題」。

### 版本
用戶裁定 **V0.26.2**（新功能按小功能一檔）。

### 並發處理
`git fetch` 後 source／main 都被 12-08 科研時事自動部署超前 1 個 commit。
- source：stash 兩檔修改 → `rebase origin/source` → `stash pop`。
- 部署包：`git merge --ff-only origin/main`。
- rebase 後重建，確保最新 `_news.json` 進入本次產物。

### 驗證
- `python scripts/gen_chem_answers.py`：HTML 68,536 bytes、XLSX 20,356 bytes，zip 結構與 XML 全部可解析。
- `python site/build.py`：18 項全綠，站名 V0.26.2。
- `python scripts/verify_build.py`：18/18。
- `python scripts/guard_data.py`：0 題改動。
- `node --check` 主腳本：通過（build 本身跳過 JS 檢查，故手動補做）。
