# 知識點小卡片（生物／化學）

2026-11-28 · WorkBuddy

## 需求

- 生物、化學兩科的 MC／LQ 按鈕**下方**加「知識點小卡片」入口。
- 入口沿用現有按鈕風格，寬度 = MC + LQ（整行），高度 = 單張 MC／LQ。
- 進入卡片頁：多張卡片，正面關鍵詞式提問、點擊翻到反面顯示內容；
  **翻面後雙擊**，卡片四角變綠。
- 翻轉動畫要貼合神智核的手帳風。
- 卡片內容按同一課題內相近、相關的知識點歸納，參考筆記與 DSE 真題。

## 資料（新增兩個檔）

```
data/bio/_cards.json   34 組 · 157 張
data/chem/_cards.json  14 組 · 84 張
```

schema：

```json
{"sid":"bio","note":"…","groups":[
  {"topic":"bio02","cards":[{"id":"bio02-c1","q":"正面提問","a":"反面內容","k":["關鍵詞"]}]}
]}
```

- `topic` 必須是該科 `subject.json` 的課題 id，前端用 `TOPICS` 反查中文標題（不重複存標題，避免漂移）。
- `id` 是 localStorage 的鍵，**必須唯一**；`verify_build.py` 已加檢查。
- 內容由 `scratch/mk_cards.py` 生成（改內容改那個檔再重跑）。每課題 4–7 張，取該課題最高頻的考點群。

## 建置管線

- `site/build.py`：新增讀 `_cards.json`（跟 `_daily`／`_lq` 同一個模式），掛 `SUB._cards`；
  `stats.cards` 也一併算好。
- `scripts/verify_build.py`：新增兩項（`bio._cards`／`chem._cards` 結構合法），
  檢查 topic 存在、q/a 非空、id 不重複 → 現在共 14 項。

## 前端（site/template.html）

1. **入口**：放在 `.dse-duo` 內第三個孩子，`grid-column:1/-1` 自動取得「MC + LQ + gap」的寬度；
   高度靠 `syncCardsEntry()` 量 `.dse-mc` 的 `offsetHeight` 寫 inline（CSS grid 無法讓第二列對齊第一列）。
   `resize` 有 150ms 節流重算；≤760px（MC／LQ 上下堆疊）不需要同步，清掉 inline 高度。
   圖釘改金色並置中（整行卡貼左上看起來像貼歪）。
2. **路由**：`#/<sid>/cards` → `viewCards()`，`navOn('pastpaper')`（沿用「真題」導航高亮）。
3. **篩選**：有 `units` 的科目（生物）用 9 個單元，否則（化學）用 14 個課題 ——
   34 個課題的 chip 要排好幾行。沿用 `.ppchip`。
4. **翻牌**：`.kc-in` `transform-style:preserve-3d`，`.kc.on` 時 `rotateY(180deg)`，
   620ms `cubic-bezier(.32,.72,0,1)`；正反面 `backface-visibility:hidden`。
5. **單擊 vs 雙擊**：反面單擊延後 300ms 才翻回正面，`dblclick` 先 `clearTimeout`；
   另外「剛翻面 420ms 內」的雙擊只當翻面（防連點誤標）。
6. **四角標綠**：`opacity` 過渡 8 條 `linear-gradient` 畫四個 L 形角標（不加 DOM）。
   狀態存 `f6note.cards.<sid>`（Array of id），刷新後仍在。
7. **手帳質感**：紙色 `--hn-paper`／反面黃便利貼 `--hn-note-y`、頂部膠帶 `::before`、
   隨機傾斜 `--tilt`（±1.2°，≤860px 不傾斜）、虛線分組標題、`--hn-serif` 標題字。

## 踩到的坑

- `.kc` 雙擊會選中文字（藍底）→ 加 `user-select:none`。
- 反面加 `translateZ(1px)` 避免 3D 反向面的鋸齒；實測文字仍比正面略軟，
  屬 13.5px 灰字在紙色底上的正常觀感，不是渲染錯誤。
- 手機若不固定高度，絕對定位的正反面會塌成 0 → 手機維持固定高度（186px），長答案靠內部捲動。
- 入口高度用 `offsetHeight`（整數）而不是 `getBoundingClientRect`（受 rotate 影響會多 2px）。

## 驗證

- `python site/build.py` → 7.22 MB；`verify_build.py` **14 項全綠**（新增兩項卡片檢查）。
- `node --check` 過主 script（207 KB）。
- 無頭 Edge（playwright channel=msedge）實測：桌面 1280／手機 390、淺色＋深色、
  生物 157 張與化學 84 張都正常；入口 `offsetWidth 1088 = 533+533+22`、`offsetHeight 99 = MC 99`。
- 互動：點擊翻面 → 再點翻回；翻面 >420ms 後雙擊 → 四角綠＋提示改「再雙擊取消」，
  再雙擊取消；剛翻面 420ms 內雙擊不標記。

## 未做

- 物理／數學沒有 `_cards.json`，入口自動隱藏（條件是 `KCC>0`）。
- 卡片內容是靜態整理，沒有接「已掌握」到熟練度／複習排程（只記在本機 localStorage）。

## 追加修復（V0.25.27.1）：iOS／微信鏡像 bug

用戶 21:43 截圖：iPad／微信一進卡片頁，看到的是**鏡像的背面文字**，正面整個不見。

原因：`backface-visibility:hidden` 在 iOS WebView 失效（背面帶 `overflow:auto` 是常見觸發條件），
背面那層 `rotateY(180deg)` 被當成普通圖層繪製，且依 DOM 順序蓋在正面之上。

修法：**不用 backface 了**。改成兩段式：

1. `.kc.turn .kc-in{transform:rotateY(90deg)}` —— 卡片轉到側面（300ms）
2. `setTimeout(300)` 時：`transition:none` → `rotateY(-90deg)` → 切換 `.on`（`visibility` 換面）→ 移除 `.turn` → 強制 reflow → 還原過渡，讓它從 −90° 轉回 0°
3. 正反面都貼在 z=0，`.kc-b` 不再 `rotateY(180)`

副作用處理：`data-anim="off"` 或 `prefers-reduced-motion` 時直接換面，不等動畫。

## 追加：已會標記視覺強化（V0.25.27.2）

四角標綠只在背面、且太弱 —— 正面完全看不出狀態。改成三件一起：

1. **正面印章** `.kc-stamp`：右上角 68px 綠墨圓章（雙環、`rotate(-7deg)`），標記時 260ms 壓章動畫。
   位置依據：`.kc-tag` 靠左、膠帶在正中，右上 0–60px 恆空；章底 59px，提問最多 2 行、頂部約 77px。
2. **正面勾選框** `.kc-tick`：`.hn-cb` 風格方框 + 「已會」，點一下即標記且**不翻面**。
   三個冒泡都要擋：`click` / `dblclick` / `keydown`；`ev.detail>1` 忽略連點第二下。
3. **進度與篩選**：頁首 `.kc-prog` 進度條（全科口徑）、每課題 `.kcg`「已會 n/m」、`只看未會` chip。

關鍵實作：
- `kcMark(el,on)` 是唯一出口（class / 勾選框 / 提示文字 / localStorage / 計數），別處直接 toggle `.bang` 會不同步。
- `kcRefreshCount()` 改用 `kcStats()` 資料口徑：頭部＝全科、組內＝本組 DOM、chip＝當前範圍未標記。
  舊版用 `#app .kc.bang` 當分子，一旦渲染期過濾就恒為 0；分母也會隨篩選變小。
- `kcApplyFilter()` 只加 `.kc-hide`、不重繪 → 已翻開的卡保持翻開；標記後刻意不立即隱藏（防塌陷跳位）。
- 背面不放章（`overflow:auto` 會裁），四角綠留著當第二層。

驗收：1280／390 × 淺色／深色、鍵盤 Space/Enter、連點勾選框、全部標記後空態、`data-anim=off`。

## 追加：DSE 常考標籤（V0.25.27.3）

需求：把 DSE 真題常考內容對到卡片上。

先試了自動匹配，兩種都不可用：
- 只用題幹 + 卡片關鍵詞 → 漏掉 VSEPR、金屬鍵、有機測試（題幹不會出現這些詞）；
- 放寬到解釋文字 → 「心」「酶」等單字關鍵詞命中整份題庫，分數完全失真。

最後做法：**人工挑選 + 資料現算**
1. `scripts/mk_cards_dse.py` 的 `CURATED` 寫死「哪些卡常考」（生物 47、化學 37），規則：課題 MC ≥ 8 題、每課題 1–3 張、取最核心的點。
2. 腳本從 `_pastpaper.json` 現算每個課題的題數與年份，寫進 `data/<sid>/_cards_dse.json`；build.py 把 `dse:{tq,yrs,extra}` 掛到卡片。
3. 前端：課題標籤後加紅墨虛線「DSE 常考」，`title` 顯示「此課題歷屆卷一共 N 題（2012–2020＋PP／SP）」；新增「★ DSE 常考」篩選。
   tooltip 用**課題口徑**的真實數字，不編造「這張卡出現 7 次」。
4. verify_build 加 2 項：有標記、且每張的 tq > 0。

## 追加：反面改為一行一個要點（V0.25.27.4）

用戶：卡片裡面的知識點要分行，不要用分號。

做法在資料端：`scratch/mk_cards.py` 新增 `fmt_a()`，把 `；` 換成 `\n`、清掉換行前後空白。
前端 `.kc-a` 已有 `white-space:pre-line`，不必改渲染。

連動調整（換行後行數變多）：
- `.kc` 198 → 216px（手機 186 → 196px）
- `.kc-a` 13.5px/1.75 → 13px/1.65

實測：241 張在 390 / 768 / 1280 三個寬度，`.kc-a` 的 `scrollHeight == clientHeight`，無一張需要內部捲動。

## 追加：句號也斷行 + 個別超長卡重整（V0.25.27.5）

用戶：有些卡沒有分號，但分行會更舒服 → 全量排查。

1. `fmt_a()` 增加「。→換行」（原本只有「；」）。效果最明顯的是「甲：…。乙：…。丙：…。」這種並列比較：
   前期／中期／後期／末期、動脈／靜脈／微血管、物理屏障／化學屏障／細胞防禦等，全部一句一行。
2. 手動重整 5 張仍偏長的卡：
   - 視覺形成：改成「光 → 角膜（折射）／→ 瞳孔…／→ 晶體…」逐步一行
   - 種間關係：捕食／競爭／互利共生／寄生／偏利共生 各一行
   - 克雷伯產物：拆成「脫羧成乙酰輔酶 A」＋「進入循環後每輪產物」
   - ADH 負反饋、優養化：箭頭鏈按階段斷行
3. 高度 216→222px（手機 208px）；390/768/1280 兩科實測零溢出，最大 7 行。
4. 踩坑：把真換行寫進 Python 字串（而不是 `\n` 轉義）直接把 mk_cards.py 弄成 SyntaxError，
   靠「多行 tuple 合併並把換行轉義」的腳本修回來。以後手動斷行一律寫 `\n`。

### 收尾：逐行去掉行尾句號

清單化後出現「最後一行有句號、上面幾行沒有」的不一致（原本用「；」分隔的段落只在句尾有一個「。」）。
`fmt_a` 改為逐行 `rstrip("。")`，只在行尾去、不碰句中，清單觀感統一。
內容與卡片高度不變，1280／390 實測零溢出。同一批不另外 bump 版本，SW 指紋改為 `V0.25.27.5-cbdc946a`。
