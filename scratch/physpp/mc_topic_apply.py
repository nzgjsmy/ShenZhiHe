# -*- coding: utf-8 -*-
"""物理卷一 MC 課題粗分校對（v2）：強特徵詞優先 → 加權關鍵詞作後備 → 人工修正表。
用法：python scratch/physpp/mc_topic_apply.py [--apply]
不改 paper==2 的 astro/atomic/energy/med。
"""
import json, sys, collections

STRONG = {
 'wave3': '透鏡 焦距 放大率 凹透鏡 凸透鏡 光心 虛像 實像 物距 像距 焦點'.split(),
 'wave2': '折射率 折射 全內反射 臨界角 光纖 棱鏡 稜鏡 斯涅爾 全反射'.split(),
 'wave1': '平面鏡 反射定律 入射線 反射線 凹鏡 凸鏡 鏡像 反射'.split(),
 'wave5': '衍射 繞射 雙縫 光柵 干涉 節線 條紋 程差 都卜勒 多普勒 水波 波前'.split(),
 'wave6': '電磁波 偏振 光譜 紅外線 紫外線 微波 無線電波 可見光 電磁譜'.split(),
 'wave7': '超聲波 分貝 音調 音品 聲速 聲波 縱波 密部 疏部 聲強 響度 聲 音叉'.split(),
 'wave4': '駐波 波腹 波節 橫波 波長 振幅 波形 週期 頻率 波速 波峰 波谷 脈衝'.split(),
 'heat1': '溫度計 溫標 攝氏 熱力學溫度 測溫 絕對零度 體脹 刻度'.split(),
 'heat2': '比熱容量 比熱 熱容量 內能 mcΔT 熱平衡 熱量 吸熱 放熱 升溫 降溫 熱水'.split(),
 'heat3': '熔化 凝固 汽化 沸騰 潛熱 熔解 液化 昇華 熔點 沸點 蒸發 物態 凝結 結冰 凝固點'.split(),
 'heat4': '傳導 對流 溫室效應 保溫 隔熱 傳熱 黑體 發射率 熱輻射 真空瓶 雙層玻璃 熱傳導'.split(),
 'heat5': '理想氣體 氣體定律 波義耳 查理 方均根 分子運動 平均動能 pV 摩爾 大氣壓 壓強'.split(),
 'mech1': '游標卡尺 螺旋測微器 測微器 米尺 秒錶 零誤差 游標 量度長度'.split(),
 'mech2': 'v–t 圖 v-t 圖 s–t 圖 s-t 圖 運動方程 斜率 圖下面積 勻加速 位移-時間 速度-時間 直線運動'.split(),
 'mech3': '牛頓 慣性 淨力 摩擦力 法向反作用力 自由體 F = ma F=ma 作用力與反作用力 斜面 支持力 摩擦'.split(),
 'mech4': '合力 分力 向量 平行四邊形 三角形法則 共點力 力的分解 力的合成 夾角'.split(),
 'mech5': '力矩 支點 重心 槓桿 力臂 鉸 傾倒 跳板 剛體'.split(),
 'mech6': '功率 動能 勢能 機械能 能量守恆 效率 作功 做功 mgh 電動機'.split(),
 'mech7': '動量 衝量 碰撞 反衝 爆炸 非彈性'.split(),
 'mech8': '拋體 拋出 斜拋 水平拋 投射 自由落體 拋物線 落體'.split(),
 'mech9': '圓周 向心 角速度 轉速 向心加速度 圓運動'.split(),
 'mech10': '萬有引力 衛星 軌道 行星 克卜勒 GM 逃逸速度 引力場 公轉 引力'.split(),
 'elec1': '電荷 電場 庫侖 電力線 電勢 電位 帶電 感應起電 靜電 電量 電容 等勢 電場線'.split(),
 'elec2': '電阻 並聯 串聯 歐姆 伏特計 安培計 等效電阻 分壓 分流 電路 內阻 電阻率 電池'.split(),
 'elec3': '保險絲 市電 千瓦時 電費 活線 中線 地線 插座 漏電 短路 家居 電器 電功率 三腳 兩腳 電熨斗 度電 耗電'.split(),
 'elec4': '磁場 磁力 磁極 螺線管 電動機 洛倫茲 右手定則 磁力線 磁矩 磁通 磁偶極 載流'.split(),
 'elec5': '感生電動勢 感生電流 感應電流 楞次 冷次 發電機 渦流 法拉第 切割 磁通量 感生 線框 金屬框'.split(),
 'elec6': '交流電 交流 變壓器 匝數 有效值 方均根 rms 峰值 輸電 升壓 降壓'.split(),
 'nuclear1': '放射性 半衰期 活度 貝克 蓋革 本底 放射源 輻射防護 游離輻射 計數率 輻射 電離'.split(),
 'nuclear2': '原子核 質子 中子 同位素 衰變 核方程 核素 原子序 質量數 核子'.split(),
 'nuclear3': '核裂變 核聚變 裂變 聚變 核能 質量虧損 核反應堆 鏈式反應 鈾 MeV 核燃料 核反應'.split(),
}

# 人工修正表：'年份 qnum' -> topic
FIX = {
 '2013 29':'elec5','2014 29':'elec4','2015 5':'mech3','2015 27':'elec2','2017 28':'elec5',
 '2018 30':'elec6','2019 29':'elec6','2020 27':'elec4','2022 25':'elec2','2022 29':'elec4',
 '2022 31':'nuclear1','2023 28':'elec3','2023 30':'elec4','2024 29':'elec4','2024 30':'elec6',
 '2016 28':'elec3','2014 6':'mech6','2017 17':'wave1','2020 29':'elec6','2012 36':'nuclear2',
 '2018 14':'wave4','2024 22':'wave7','2013 28':'elec4','2019 23':'elec1','2025 31':'nuclear1',
 '2023 3':'heat5','2023 8':'mech3','2023 10':'mech6','2023 23':'elec1','2024 7':'mech6',
 '2018 15':'wave4','2014 2':'heat3','2015 2':'heat2','2015 29':'elec3','2016 31':'elec2',
 '2018 3':'heat2','2024 9':'mech7','2016 5':'mech2','2019 8':'mech3','2019 27':'elec4',
 '2020 5':'mech3','2022 5':'mech3','2022 6':'mech3','2020 29 ':'elec6',
 '2012 24':'elec1','2016 4':'mech1','2016 29':'elec4','2018 1':'heat4','2019 31':'nuclear1',
 '2013 36':'nuclear3','2012 17':'wave2','2013 12':'mech6','2021 6':'mech3',
 '2013 33':'elec3','2015 24':'elec5','2020 2':'heat2','2022 23':'elec1','2023 1':'heat4',
}

def strong(e):
    sc={}
    for k,ks in STRONG.items():
        s=0
        for w in ks:
            c=e.count(w)
            if c: s+=min(c,3)*(2 if len(w)>1 else 0.5)
        if s: sc[k]=s
    if not sc: return None,0
    t=sorted(sc.items(), key=lambda kv:-kv[1])
    return t[0][0], (t[0][1]-(t[1][1] if len(t)>1 else 0))

def main(apply=False):
    p='data/phys/_pastpaper.json'
    d=json.load(open(p,encoding='utf-8'))
    changed=0; zz=[]; rows=[]
    for y,qs in d['years'].items():
        for q in qs:
            if q.get('paper')!=1: continue
            e=(q.get('explanation') or '').replace('\n',' ')
            t,m=strong(e)
            key='%s %s'%(y,q['qnum'])
            if key in FIX: t=FIX[key]
            if not t: t='zz'; zz.append(key)
            rows.append((key,q.get('topic'),t,m))
            if apply and q.get('topic')!=t:
                q['topic']=t; changed+=1
    print('P1 total',len(rows),'-> zz:',zz)
    print('changed',sum(1 for r in rows if r[1]!=r[2]))
    if apply:
        json.dump(d,open(p,'w',encoding='utf-8'),ensure_ascii=False,indent=1)
        print('applied, changed',changed)

if __name__=='__main__':
    main('--apply' in sys.argv)
