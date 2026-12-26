# -*- coding: utf-8 -*-
"""T12 修复 Step1（v2，已修正 THT 焊盘跨层 + 独立删过孔）：14 条 Safe Spacing 的删线/改线 + A* 补线
   输出 t12_edits_step1.json {dels:[line ids], delv:[via ids], lines, vias}
"""
import json, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t12_router as R

WS = r'C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work'
C = R.init(os.path.join(WS, 't12_copper_import.json'))
EP = (13.21, 4.80, 14.79, 9.20)   # U3.15 EP 多边形 bbox（EDA DRC 按 bbox 判定）

def find_line(net, lay, p1, p2, tol=0.03):
    hits = []
    for t in C['lines']:
        if t['net'] != net or t['lay'] != lay: continue
        if (math.hypot(t['u1'] - p1[0], t['v1'] - p1[1]) < tol and math.hypot(t['u2'] - p2[0], t['v2'] - p2[1]) < tol) or \
           (math.hypot(t['u2'] - p1[0], t['v2'] - p1[1]) < tol and math.hypot(t['u1'] - p2[0], t['v1'] - p2[1]) < tol):
            hits.append(t['id'])
    assert len(hits) == 1, ('find_line', net, lay, p1, p2, hits)
    return hits[0]

def find_via(net, u, v, tol=0.03):
    hits = [w['id'] for w in C['vias'] if w['net'] == net and math.hypot(w['u'] - u, w['v'] - v) < tol]
    assert len(hits) == 1, ('find_via', net, u, v, hits)
    return hits[0]

dels = []; delv = []; lines_out = []; vias_out = []; extra = []
def L(net, lay, u1, v1, u2, v2, w=10):
    lines_out.append({'net': net, 'lay': lay, 'u1': round(u1, 2), 'v1': round(v1, 2), 'u2': round(u2, 2), 'v2': round(v2, 2), 'w': w})
def V(net, u, v):
    vias_out.append({'net': net, 'u': round(u, 2), 'v': round(v, 2), 'd': 23.622, 'h': 11.811})

# ---------- 待删 ----------
dels.append(find_line('SW_L1', 2, (12.21, 3.22), (14.06, 5.07)))
dels.append(find_line('SW_L1', 2, (14.06, 5.07), (15.02, 5.07)))
dels.append(find_line('SW_L1', 2, (15.02, 5.07), (15.45, 5.50)))
dels.append(find_line('KEY2', 2, (33.00, 31.02), (33.00, 28.71)))  # 竖段穿 J1 左定位孔
dels.append(find_line('USB_MOD_VBUS', 17, (53.13, 31.98), (67.75, 31.98)))
dels.append(find_line('LCD_MOSI', 17, (55.24, 30.04), (46.39, 21.19)))
dels.append(find_line('LCD_MOSI', 17, (61.92, 30.04), (55.24, 30.04)))
dels.append(find_line('SD_CS', 16, (42.06, 30.09), (60.84, 30.09)))
dels.append(find_line('GND', 1, (31.68, 29.37), (31.74, 29.43)))
dels.append(find_line('GND', 1, (31.74, 29.43), (32.77, 29.43)))
dels.append(find_line('GND', 1, (32.77, 28.45), (32.77, 29.43)))
dels.append(find_line('GND', 1, (40.32, 29.37), (40.26, 29.43)))
dels.append(find_line('GND', 1, (40.26, 29.43), (39.22, 29.43)))
dels.append(find_line('GND', 1, (39.22, 28.45), (39.22, 29.43)))
dels.append(find_line('CC2', 15, (37.75, 29.49), (38.60, 29.49)))
dels.append(find_line('CC2', 15, (38.60, 29.49), (48.44, 19.65)))
dels.append(find_line('4G_BOOT', 1, (13.90, 8.70), (13.90, 9.56)))
dels.append(find_line('4G_BOOT', 1, (14.50, 8.70), (13.90, 8.70)))
delv.append(find_via('4G_BOOT', 13.90, 9.56))
print('dels lines', len(dels), 'delv', len(delv))

C['lines'] = [t for t in C['lines'] if t['id'] not in set(dels)]
C['vias'] = [v for v in C['vias'] if v['id'] not in set(delv)]
R.rebuild()
R.OBS[2].append(('rect', '__EP__', EP, 'EP'))

# ---------- 手工新线 ----------
# KEY2 竖段穿 J1 左定位孔 → 左移到 u=32.425 的夹缝（pad13 铜右缘 32.18 / 孔缘 32.67 之间，两边间隙各 0.118mm）
L('KEY2', 2, 33.00, 31.02, 32.425, 30.45); L('KEY2', 2, 32.425, 30.45, 32.425, 28.75); L('KEY2', 2, 32.425, 28.75, 33.00, 28.71)
# GND：J1.13/14(通孔) → A1B12/B1A12 贴片 GND 焊盘，绕开两个定位孔
L('GND', 1, 31.68, 29.37, 32.77, 28.45)
L('GND', 1, 40.32, 29.37, 40.25, 28.75); L('GND', 1, 40.25, 28.75, 39.22, 28.45)
# 4G_BOOT：过孔从 (13.90,9.56) 挪到 (13.70,9.70)（离 U3.15 EP bbox 0.2）
V('4G_BOOT', 13.70, 9.70); L('4G_BOOT', 17, 13.70, 9.70, 13.90, 9.56); L('4G_BOOT', 1, 14.50, 8.70, 13.70, 9.70)

def add_extra(net, lay, u1, v1, u2, v2, w=10):
    extra.append((lay, 'seg', net, (u1, v1, u2, v2, w * R.MIL), 'virt'))
def add_extra_via(net, u, v):
    for lay in R.LAYERS: extra.append((lay, 'circ', net, (u, v, 23.622 * R.MIL / 2), 'virt'))
print('== validate manual lines/vias')
bad = 0
for l in lines_out:
    g, blk = R.check_seg(l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], l['w'], clear=0.1001, extra=extra)
    ok = g >= 0.1001
    if not ok: bad += 1
    print('  %s %-13s lay%-2d (%.2f,%.2f)-(%.2f,%.2f) gap=%.3f %s' % ('OK ' if ok else 'BAD', l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], g, blk[:3] if blk else ''))
    add_extra(l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], l['w'])
for v in vias_out:
    g, blk = R.check_via(v['net'], v['u'], v['v'], extra=extra)
    ok = g >= 0.1001
    if not ok: bad += 1
    print('  %s VIA %-10s (%.2f,%.2f) gap=%.3f %s' % ('OK ' if ok else 'BAD', v['net'], v['u'], v['v'], g, blk[:3] if blk else ''))
    add_extra_via(v['net'], v['u'], v['v'])
print('manual bad:', bad)

# ---------- A* ----------
def astar_route(net, pa, pb, w=10, prefer=None, via_cost=14, prefer_cost=1.5, tag=''):
    res = R.connect(net, pa, pb, prefer_layer=prefer, via_cost=via_cost, prefer_cost=prefer_cost, extra=extra, w_mil=w)
    if not res:
        print('  NO PATH', tag, net, pa['ref'], pa['num'], '->', pb['ref'], pb['num']); return False
    for (lay, u1, v1, u2, v2) in res['segs']:
        if abs(u1 - u2) < 0.01 and abs(v1 - v2) < 0.01: continue
        L(net, lay, u1, v1, u2, v2, w); add_extra(net, lay, u1, v1, u2, v2, w)
    for (l1, vv, l2) in res['vias']:
        V(net, vv[0], vv[1]); add_extra_via(net, vv[0], vv[1])
    print('  A* %-11s %s.%s->%s.%s segs=%d vias=%d layers=%s' % (net, pa['ref'], pa['num'], pb['ref'], pb['num'], len(res['segs']), len(res['vias']), sorted(set(s[0] for s in res['segs']))))
    return True

print('== A* routes')
R.comp_face['U3'] = 2; R.comp_face['L2'] = 2
ok1 = astar_route('SW_L1', {'ref': 'U3', 'num': '8', 'u': 15.45, 'v': 5.50}, {'ref': 'L2', 'num': '1', 'u': 7.69, 'v': 15.80}, 10, prefer=2, via_cost=40, prefer_cost=4, tag='SW_L1')
R.comp_face['__A'] = 17; R.comp_face['__B'] = 17
ok2 = astar_route('LCD_MOSI', {'ref': '__A', 'num': 's', 'u': 61.92, 'v': 30.04}, {'ref': '__B', 'num': 't', 'u': 46.39, 'v': 21.19}, 10, prefer=17, via_cost=30, prefer_cost=3, tag='LCD_MOSI')
R.comp_face['__C'] = 16; R.comp_face['__D'] = 16
ok3 = astar_route('SD_CS', {'ref': '__C', 'num': 's', 'u': 42.06, 'v': 30.09}, {'ref': '__D', 'num': 't', 'u': 60.84, 'v': 30.09}, 10, prefer=16, via_cost=30, prefer_cost=3, tag='SD_CS')
R.comp_face['__E'] = 15; R.comp_face['__F'] = 15
ok4 = astar_route('CC2', {'ref': '__E', 'num': 's', 'u': 37.75, 'v': 29.49}, {'ref': '__F', 'num': 't', 'u': 48.44, 'v': 19.65}, 10, prefer=15, via_cost=30, prefer_cost=3, tag='CC2')
R.comp_face['__G'] = 17; R.comp_face['__H'] = 17
ok5 = astar_route('USB_MOD_VBUS', {'ref': '__G', 'num': 's', 'u': 53.13, 'v': 31.98}, {'ref': '__H', 'num': 't', 'u': 67.75, 'v': 31.98}, 10, prefer=17, via_cost=30, prefer_cost=3, tag='USB_MOD_VBUS')
# SW_L1: U3.9 也要与 U3.8 共网（原小环 dfaaae/0e6691/06d9b2 仍在，连接 15.45,5.5 与 15.45,6.0）
print('A* ok:', ok1, ok2, ok3, ok4, ok5)
json.dump({'dels': dels, 'delv': delv, 'lines': lines_out, 'vias': vias_out}, open(os.path.join(HERE, 't12_edits_step1.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('written t12_edits_step1.json  dels', len(dels), 'delv', len(delv), 'lines', len(lines_out), 'vias', len(vias_out))
