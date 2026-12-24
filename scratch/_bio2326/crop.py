# -*- coding: utf-8 -*-
"""按人工确认的 bbox 裁剪插图 -> site/img/pp/<year>/fNN.webp / oNN.webp"""
import json, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "site", "img", "pp")
P23 = os.path.join(ROOT, "scratch", "_pp_pages", "2023A")
P24 = os.path.join(ROOT, "scratch", "_bio2326", "pages", "2024P1A")
P25 = os.path.join(ROOT, "scratch", "_bio2326", "pages", "2025P1A")
P26 = os.path.join(ROOT, "scratch", "_bio2326", "pages", "2026Full")

# (dst, src_dir, page, bbox, rotate180, [extra (src_dir,page,bbox,rot180)...])
CROPS = [
    # ---------------- 2023 ----------------
    ("2023/f01.webp", P23, 2, (60, 430, 1530, 1140), False),
    ("2023/f05.webp", P23, 3, (425, 450, 1005, 885), False),
    ("2023/o06.webp", P23, 3, (185, 1000, 1165, 1975), False),
    ("2023/f07.webp", P23, 4, (325, 265, 1385, 615), False),
    ("2023/f10.webp", P23, 4, (465, 1485, 1165, 1915), False),
    ("2023/f12.webp", P23, 5, (85, 730, 1465, 1245), False),
    ("2023/f22.webp", P23, 7, (445, 1055, 1115, 1515), False),
    ("2023/f24.webp", P23, 8, (145, 380, 1325, 695), False),
    ("2023/f26.webp", P23, 8, (215, 1390, 1015, 1760), False),
    ("2023/f27.webp", P23, 9, (375, 275, 935, 450), False),
    ("2023/f31.webp", P23, 10, (505, 210, 1165, 570), False),
    ("2023/f32.webp", P23, 10, (135, 830, 1315, 1260), False),
    ("2023/f34.webp", P23, 11, (605, 220, 1095, 595), False),
    ("2023/o36.webp", P23, 11, (235, 1210, 1305, 1915), False),
    # ---------------- 2024 ----------------
    ("2024/f03.webp", P24, 2, (90, 730, 1275, 1205), False),
    ("2024/f04.webp", P24, 3, (415, 220, 815, 605), False),
    ("2024/o05.webp", P24, 3, (195, 965, 1205, 1245), False),
    ("2024/f08.webp", P24, 4, (375, 270, 1115, 670), False),
    ("2024/f12.webp", P24, 5, (155, 165, 1315, 710), False),
    ("2024/f14.webp", P24, 5, (365, 1260, 1035, 1770), False),
    ("2024/f15.webp", P24, 6, (305, 260, 1195, 575), False),
    ("2024/f19.webp", P24, 7, (125, 200, 1425, 675), False),
    ("2024/f27.webp", P24, 9, (205, 210, 955, 715), False),
    ("2024/f32.webp", P24, 10, (545, 1240, 1025, 1595), False),
    ("2024/f34.webp", P24, 11, (415, 310, 1115, 735), False),
    # ---------------- 2025 ----------------
    ("2025/f01.webp", P25, 2, (155, 240, 1345, 875), False),
    ("2025/f05.webp", P25, 3, (235, 330, 1055, 675), False),
    ("2025/f08.webp", P25, 4, (215, 160, 915, 415), False),
    ("2025/f09.webp", P25, 4, (115, 810, 1445, 1555), False),
    ("2025/f10.webp", P25, 5, (165, 220, 1255, 915), False),
    ("2025/o10.webp", P25, 5, (145, 990, 1435, 2010), False),
    ("2025/f17.webp", P25, 7, (360, 1280, 1255, 1730), False),
    ("2025/f18.webp", P25, 8, (225, 180, 1135, 865), False),
    ("2025/f24.webp", P25, 10, (145, 320, 1145, 635), False),
    ("2025/o24.webp", P25, 10, (175, 885, 1475, 2065), False),
    ("2025/f25.webp", P25, 11, (365, 230, 1115, 695), True),
    ("2025/f25.webp", P25, 11, (155, 730, 1355, 1205), True),
    ("2025/f28.webp", P25, 12, (215, 280, 1105, 1230), False),
    ("2025/o28.webp", P25, 12, (235, 1265, 1005, 2025), False),
    ("2025/f29.webp", P25, 13, (435, 90, 1045, 430), False),
    ("2025/f31.webp", P25, 13, (185, 1225, 1165, 1855), False),
    ("2025/f32.webp", P25, 14, (115, 115, 1325, 595), False),
    ("2025/f33.webp", P25, 14, (265, 945, 1015, 1305), False),
    # ---------------- 2026 ----------------
    ("2026/f05.webp", P26, 6, (235, 280, 975, 845), False),
    ("2026/f08.webp", P26, 7, (205, 180, 1495, 595), False),
    ("2026/f08.webp", P26, 7, (505, 730, 1015, 1015), False),
    ("2026/f09.webp", P26, 7, (525, 1140, 995, 1655), False),
    ("2026/f10.webp", P26, 8, (575, 120, 1245, 395), False),
    ("2026/f11.webp", P26, 8, (315, 370, 1295, 635), False),
    ("2026/f14.webp", P26, 9, (185, 330, 1125, 1325), False),
    ("2026/f15.webp", P26, 10, (275, 110, 1245, 345), False),
    ("2026/f17.webp", P26, 10, (265, 530, 1115, 755), False),
    ("2026/f18.webp", P26, 11, (165, 90, 1245, 375), False),
    ("2026/f19.webp", P26, 11, (115, 570, 1335, 775), False),
    ("2026/f20.webp", P26, 12, (75, 90, 1135, 295), False),
    ("2026/f23.webp", P26, 13, (345, 100, 1315, 375), False),
    ("2026/f25.webp", P26, 14, (125, 100, 1405, 375), False),
    ("2026/f26.webp", P26, 14, (285, 450, 1015, 605), False),
    ("2026/o26.webp", P26, 14, (135, 630, 1135, 1005), False),
    ("2026/f27.webp", P26, 15, (265, 170, 1135, 415), False),
    ("2026/f31.webp", P26, 16, (195, 260, 655, 465), False),
    ("2026/f32.webp", P26, 17, (245, 95, 1255, 330), False),
    ("2026/f35.webp", P26, 18, (185, 90, 1155, 385), False),
]


def load(src, page, rot):
    p = os.path.join(src, "p%03d.%s" % (page, "jpg" if src == P23 else "png"))
    im = Image.open(p).convert("RGB")
    if rot:
        im = im.rotate(180)
    return im


def main():
    # 允许同 dst 多次 => 纵向拼接
    ops = {}
    for dst, src, page, box, rot in CROPS:
        im = load(src, page, rot)
        crop = im.crop(box)
        ops.setdefault(dst, []).append(crop)
    for dst, parts in ops.items():
        out = os.path.join(OUT, dst)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        if len(parts) == 1:
            img = parts[0]
        else:
            w = max(p.width for p in parts)
            h = sum(p.height for p in parts) + 12 * (len(parts) - 1)
            img = Image.new("RGB", (w, h), "white")
            y = 0
            for p in parts:
                img.paste(p, ((w - p.width) // 2, y))
                y += p.height + 12
        # 去掉过大的白边（可选先不做）
        img.save(out, "WEBP", quality=82)
        print(dst, img.size)


if __name__ == "__main__":
    main()
