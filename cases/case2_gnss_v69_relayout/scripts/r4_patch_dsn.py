# -*- coding: utf-8 -*-
"""T12: r4_raw.dsn (EDA 导出) -> r4.dsn (Freerouting 可用的修复版)
   1) 去掉 EDA 导出的伪 keepout(ko...)，换成真实定位孔/槽 8 个（J3 随座子下移 1.2mm 已更新）
   2) 声明内电层平面 GND/Inner1、3V3/Inner4（覆盖全板 1421.26 x 2834.65）
   3) via0 过孔盘 12 -> 24 mil（0.6mm 外径 / 0.3mm 孔）
   4) 末尾补空的 (wiring)
"""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
MIL = 39.3701
BW, BL = 36.1, 74.0
HOLES = [  # name, u, v, r_mil  (R4 新摆位：J1 v+0.35; J3->(48.5,10.9) rot90; SW1/J5 不变)
    ('hol0', 38.98, 30.25, 25.6),   # J1 定位柱 1
    ('hol1', 33.02, 30.25, 25.6),   # J1 定位柱 2
    ('hol2', 52.84, 6.74, 31.5),    # J3 定位孔 r0.5 (J3 rot90 后)
    ('hol3', 43.84, 15.04, 27.6),   # J3 定位孔 r0.4
    ('hol4', 62.50, 31.80, 29.5),   # SW1 槽 1
    ('hol5', 65.50, 31.80, 29.5),   # SW1 槽 2
    ('hol6', 54.50, 21.95, 31.5),   # J5 定位槽 1
    ('hol7', 54.50, 29.95, 31.5),   # J5 定位槽 2
]
LAYERS = ['TopLayer', 'Inner1', 'Inner2', 'Inner3', 'Inner4', 'BottomLayer']
W, H = round(BW * MIL, 2), round(BL * MIL, 2)   # 1421.26, 2834.65

src = open(os.path.join(HERE, 'r4_raw.dsn'), encoding='utf-8', errors='replace').read().splitlines()
out = []
in_struct = False
inserted = False
removed = 0
for line in src:
    if line.strip() == '(structure':
        in_struct = True; out.append(line); continue
    if in_struct and '(keepout' in line:
        removed += 1; continue
    if in_struct and not inserted and line.strip() == '(via via0)':
        for (hn, hu, hv, hr) in HOLES:
            x = (BW - hv) * MIL; y = (BL - hu) * MIL
            for ly in LAYERS:
                out.append('    (keepout %s_%s (circle %s %.1f %.1f %.1f))' % (hn, ly, ly, round(x, 1), round(y, 1), hr))
        out.append('    (plane GND (polygon Inner1 0 0 0 0 %s %s %s %s 0 0 0))' % (H, W, H, W))
        out.append('    (plane 3V3 (polygon Inner4 0 0 0 0 %s %s %s %s 0 0 0))' % (H, W, H, W))
        inserted = True
    out.append(line)
print('removed keepouts', removed)
assert inserted

# via0 padstack 12 -> 24
txt = '\n'.join(out) + '\n'
for ly in LAYERS:
    txt = txt.replace('(shape (circle %s 12))' % ly, '(shape (circle %s 24))' % ly)

# (wiring): raw has no wiring section -> insert before final ')'
idx = txt.rstrip().rfind(')')
txt = txt[:idx] + '\n    (wiring)\n' + txt[idx:]

open(os.path.join(HERE, 'r4.dsn'), 'w', encoding='utf-8', newline='\n').write(txt)
print('r4.dsn written', len(txt), 'bytes; removed keepouts', removed)
# quick checks
print('plane GND:', '(plane GND' in txt, '| plane 3V3:', '(plane 3V3' in txt)
print('via0 shapes 24:', txt.count('(shape (circle TopLayer 24))'), '| wiring:', '(wiring)' in txt)
i = txt.find('(boundary'); print(txt[i:i+110].replace('\n', ' '))
