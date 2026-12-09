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
- 提交：source `e90bf63`、部署 `670d53c`。

## V0.26.2.1 — 答案模式改為逐格揭示

- 用戶反饋：開啟答案模式時全部題號一次變成 ABCD，不符合預期。
- `site/template.html` 的 `ppToggleAnsMode()` 改為：開關只切換模式，所有題號格強制回到 `data-show="num"`；未揭示格 title 改為「點一下顯示答案」，不再在 tooltip 提前洩漏答案。
- `ppCellClick()` 還原題號後的 title 同步改為「點一下顯示答案」；關閉模式時全部題號復位，title 恢復原本含答案格式。
- 逐格点击行为不变：模式开时点格显示答案，再点还原；模式关时点格跳题。
- 用戶裁定版本 **V0.26.2.1**（byte-level 小修）。
- 驗證：`build.py` 18 項全綠、`verify_build.py` 18/18、`guard_data.py` 0 題改動。

## V0.26.2.1 — 生物比照化學：答案模式＋一鍵答案表

- 新增 `extras/bio/answerkey.json`（`id: answerkey`、`type: answerkey`、`order: 2`），仿化學答案表卡：2012–2022 ＋ PP／SP 共 13 份卷 467 題；答案與答對率直接讀 `SUB._pastpaper`，不另存副本。
- `site/template.html` 答案模式開關條件由 `SUB.id==='chem'` 改為 `extraById('answerkey')`，化學與生物（以及日後任何有答案表的科目）都顯示。
- 真題頁原有「🔑 答案表」按钮（`onclick="go('#/extras/answerkey')"`）對生物自動生效，無需另寫跳轉邏輯；答案表點格 `akJump()` 可跳回對應題目。
- 用戶沿用上一輪裁定版本 **V0.26.2.1**，兩批改動一起發。
- 驗證：`build.py` 18 項全綠、`verify_build.py` 18/18、`guard_data.py` 0 題改動；構建產物含「生物卷一（MC）答案表」與新提示文案。
- 提交：source `12badd0`、部署 `a57f8be`。線上 `SW_VERSION = V0.26.2.1-bb22c7e7`，生物答案表與新提示文案已生效。

## V0.26.2.2 — 答案表點題號展開題解

- 用戶反饋：答案表點格直接跳題太麻煩，希望改為在該年份卡片下方展開題解。
- `site/extras.js`：新增 `akToggle(y,n,btn)`／`akFindQ()`／`bankHas()`；點格不再呼叫 `akJump()`，而是在同年卡片的 `.akdetail` 容器內渲染題解（Markdown 走既有 `mdLite(ppMarks(...))`），附來源徽章「依筆記整理／自編」與次要「前往該題 ↗」按鈕。
- 同一格再點收起，點其他格切換並更新高亮；每年卡片各自一個展開區，互不干擾。
- `site/template.html`：新增 `.akcell.on`／`.akdetail`／`.akdh`／`.akgo` 樣式，全部用語意變數，深色模式自動適配。
- 用戶裁定版本 **V0.26.2.2**（沿用 V0.26.2.x 小修線）。
- 驗證：`build.py` 18 項全綠、`verify_build.py` 18/18、`guard_data.py` 0 題改動、`node --check` 主腳本通過。
- 提交：source `32253f0`、部署 `09bb5d2`。線上 `SW_VERSION = V0.26.2.2-bb22c7e7`，`akToggle`／`.akdetail` 已生效。

## V0.26.2.3 — 題解展開動畫

- 用戶反馈：展開太僵硬，要求加動畫。
- `site/template.html`：`.akdetail` 改為 `max-height:0`＋`opacity:0`＋`pointer-events:none`，`transition` 同時過渡 max-height／opacity／margin-top／padding／上下邊框寬度（0.3s cubic-bezier）；`.akdetail.open` 展開並淡入。
- `site/extras.js`：移除內聯 `display:none`，改由 `.open` class 控制；新增 `akOpen()`／`akClose()`：展開時先量 `scrollHeight` 再從 0 過渡到實際高度，動畫結束（`transitionend`）後設 `max-height:none`，避免題解內圖片 Load 完被裁切；收起時先固定目前高度再回到 0。
- 用戶裁定版本 **V0.26.2.3**（沿用 V0.26.2.x 小修線）。
- 驗證：`build.py` 18 項全綠、`verify_build.py` 18/18、`guard_data.py` 0 題改動、`node --check` 主腳本通過。
- 提交：source `d958f96`、部署 `74f8525`。線上 `SW_VERSION = V0.26.2.3-bb22c7e7`，動畫樣式與 `akOpen`／`akClose` 已生效。

## V0.26.2.4 — 題解逐句隔行（全科統一準則）

- 用戶要求：化學、生物題解每一句隔行顯示，日後物理也比照。
- `site/template.html`：新增 `ppSentences()`——把同行內以 `。！？` 結尾的句子拆成獨立段落（`\n\n` → `mdLite` 的 `<p>`）；用 `fence` 狀態跳過程式碼圍欄，表格／清單／標題／引用／圖片／HTML table 行原樣保留；同時處理誤存的字面 `\n`。
- 渲染鏈統一為 `mdLite(ppSentences(ppMarks(q.explanation)))`：真題頁題解（template.html）與答案表展開題解（extras.js `akToggle`）兩處都改，日後物理只要走同一函式即自動生效。
- **未改任何題庫資料**：化學 575 條、生物 467 條題解即時受惠，`guard_data.py` 保持 0 改動。
- 準則寫入 `SHARED-MEMORY.md` §9.1（適用化物生，日後 phys 比照）與 §9.2（新寫題解按句斷行）。
- 用戶裁定版本 **V0.26.2.4**（沿用 V0.26.2.x 小修線）。
- 驗證：`build.py` 18 項全綠、`guard_data.py` 0 改動、`node --check` 通過；node 實測化學 Q1 拆成 4 段、表格行不受影響。
- 提交：source `e4d3b44`、部署 `3c0142f`。線上 `SW_VERSION = V0.26.2.4-bb22c7e7`，逐句拆分函式與兩處呼叫已生效。
