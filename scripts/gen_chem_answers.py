# -*- coding: utf-8 -*-
"""從 data/chem/_pastpaper.json 生成「DSE 化學 卷一 MC 答案與得分率」HTML + XLSX。

用法：
    python scripts/gen_chem_answers.py

與生物版不同：化學題庫本身已有每題 answer / pct，不需另存 _mc_answers.json。
PP（練習卷）／SP（樣本試卷）pct = 0，只顯示答案、不計入平均與最難／最易。
XLSX 用標準庫 zipfile 寫入，避免依賴 openpyxl。
"""
import json
import os
import zipfile

import gen_mc_answers as bio

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "chem", "_pastpaper.json")
TPL = os.path.join(ROOT, "data", "chem", "_mc_answers_template.html")
OUT_HTML = os.path.join(ROOT, "extras", "chem", "化學DSE_卷一MC_答案與得分率.html")
OUT_XLSX = os.path.join(ROOT, "extras", "chem", "化學DSE_卷一MC_答案與得分率_2012-2025.xlsx")
CARD = os.path.join(ROOT, "extras", "chem", "dse_chem_mc_answers.json")

SAMPLE = bio.SAMPLE


def load():
    d = json.load(open(DATA, encoding="utf-8"))
    years = {y: sorted(qs, key=lambda q: q["qnum"]) for y, qs in d["years"].items()}
    keys = sorted([k for k in years if k not in SAMPLE], key=lambda k: int(k))
    keys += [k for k in SAMPLE if k in years]
    return [(k, years[k]) for k in keys]


def build_html(data):
    tpl = open(TPL, encoding="utf-8").read()
    allp = [q["pct"] for _, qs in data for q in qs if (q.get("pct") or 0) > 0]
    st = bio.stats([q for _, qs in data if _ not in SAMPLE for q in qs])
    nq = sum(len(qs) for _, qs in data)
    sub = ("資料來源：2012–2025 各年《評卷參考》卷一甲部答案表（括號內為答對百分率）；"
           "PP（練習卷）、SP（樣本試卷）另據其評卷參考補入，<b>這兩份卷官方沒有公布答對率</b>。<br>\n"
           "    共 <b>%d</b> 個年份、<b>%d</b> 條題目（2015 年有一題官方刪除，不計入統計）。"
           % (len(data), nq))
    kpi = ('\n    <div class="kpi"><div class="lab">全期平均答對率</div><div class="val">%.1f<small>%%</small></div></div>\n'
           '    <div class="kpi"><div class="lab">最易一題</div><div class="val">%d<small>%%</small></div></div>\n'
           '    <div class="kpi"><div class="lab">最難一題</div><div class="val">%d<small>%%</small></div></div>\n'
           '    <div class="kpi"><div class="lab">統計題目數</div><div class="val">%d<small>題</small></div></div>'
           % (st["avg"], max(allp), min(allp), len(allp)))
    html = (tpl.replace("{{SUB}}", sub).replace("{{KPI}}", kpi)
            .replace("<!--T1-->", bio.table_summary(data))
            .replace("<!--T2-->", bio.table_matrix(data))
            .replace("<!--T3-->", bio.table_rank(data, 15, True))
            .replace("<!--T4-->", bio.table_rank(data, 8, False)))
    open(OUT_HTML, "w", encoding="utf-8").write(html)
    return len(html)


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


def col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def cell(ref, val, bold=False):
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        return '<c r="%s"%s><v>%s</v></c>' % (ref, ' s="1"' if bold else "", val)
    return ('<c r="%s" t="inlineStr"%s><is><t xml:space="preserve">%s</t></is></c>'
            % (ref, ' s="1"' if bold else "", esc(val)))


def xml_sheet(rows):
    body = []
    for ri, row in enumerate(rows, 1):
        cs = "".join(cell("%s%d" % (col(ci), ri), v, bold=(ri == 1)) for ci, v in enumerate(row, 1))
        body.append('<row r="%d">%s</row>' % (ri, cs))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
            '<sheetData>%s</sheetData></worksheet>' % "".join(body))


def build_xlsx(data):
    sheets = []

    rows = [["年份", "題數", "平均答對率", "最高", "最低", "中位數"]]
    for y, qs in data:
        st = bio.stats(qs)
        rows.append([y, len(qs)] + ([round(st["avg"], 1), st["max"], st["min"], round(st["med"], 1)] if st else ["—"] * 4))
    sheets.append(rows)

    rows = [["年份", "題號", "答案", "答對率(%)"]]
    for y, qs in data:
        for q in qs:
            p = q.get("pct") or 0
            rows.append([y, q["qnum"], q["answer"], p if p else "—"])
    sheets.append(rows)

    keys = [y for y, _ in data]
    idx = {y: {q["qnum"]: q for q in qs} for y, qs in data}
    maxq = max(max(q["qnum"] for q in qs) for _, qs in data)
    rows = [["題號"] + keys]
    for n in range(1, maxq + 1):
        row = [n]
        for y in keys:
            q = idx[y].get(n)
            if not q:
                row.append("—")
            else:
                p = q.get("pct") or 0
                row.append("%s %s" % (q["answer"], "%d%%" % p if p else "—"))
        rows.append(row)
    sheets.append(rows)

    flat = []
    for y, qs in data:
        if y in SAMPLE:
            continue
        for q in qs:
            p = q.get("pct") or 0
            if p > 0:
                flat.append((p, y, q["qnum"], q["answer"]))
    hardest = sorted(flat, key=lambda t: (t[0], t[1], t[2]))[:30]
    sheets.append([["排名", "年份", "題號", "答案", "答對率(%)"]]
                  + [[i, y, qn, a, p] for i, (p, y, qn, a) in enumerate(hardest, 1)])

    rows = [["年份"] + list("ABCD")]
    for y, qs in data:
        rows.append([y] + [sum(1 for q in qs if q["answer"] == k) for k in "ABCD"])
    sheets.append(rows)

    names = ["概覽", "逐年明細", "答案矩陣", "最難題目", "答案分佈"]
    ct = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
          '<Default Extension="xml" ContentType="application/xml"/>',
          '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
          '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
    for i in range(len(sheets)):
        ct.append('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' % (i + 1))
    ct.append('</Types>')

    wb = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
          '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
          'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>']
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i, name in enumerate(names, 1):
        wb.append('<sheet name="%s" sheetId="%d" r:id="rId%d"/>' % (esc(name), i, i))
        rels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>' % (i, i))
    wb.append('</sheets></workbook>')
    rels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>' % (len(sheets) + 1))
    rels.append('</Relationships>')

    styles = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
              '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
              '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font>'
              '<font><b/><sz val="11"/><name val="Calibri"/></font></fonts>'
              '<fills count="2"><fill><patternFill patternType="none"/></fill>'
              '<fill><patternFill patternType="gray125"/></fill></fills>'
              '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
              '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
              '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
              '<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>'
              '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
              '</styleSheet>')

    root_rels = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                 '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
                 '</Relationships>')

    with zipfile.ZipFile(OUT_XLSX, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", "".join(ct))
        z.writestr("_rels/.rels", root_rels)
        z.writestr("xl/workbook.xml", "".join(wb))
        z.writestr("xl/_rels/workbook.xml.rels", "".join(rels))
        z.writestr("xl/styles.xml", styles)
        for i, rows in enumerate(sheets, 1):
            z.writestr("xl/worksheets/sheet%d.xml" % i, xml_sheet(rows))


def update_card():
    d = json.load(open(CARD, encoding="utf-8"))
    for f in d["files"]:
        p = os.path.join(os.path.dirname(CARD), f["name"])
        f["size"] = os.path.getsize(p)
        f["type"] = f["name"].rsplit(".", 1)[-1].lower()
    with open(CARD, "w", encoding="utf-8") as fh:
        json.dump(d, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def main():
    data = load()
    h = build_html(data)
    build_xlsx(data)
    update_card()
    print("HTML %d bytes -> %s" % (h, OUT_HTML))
    print("XLSX %d bytes -> %s" % (os.path.getsize(OUT_XLSX), OUT_XLSX))


if __name__ == "__main__":
    main()
