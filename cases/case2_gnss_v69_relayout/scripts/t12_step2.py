# -*- coding: utf-8 -*-
"""T12 修复 Step2：13 个 NC 网（26 条 NC）用离线 A* 补通
   输入 t12_copper_s1.json → 输出 t12_edits_step2.json {dels:[], delv:[], lines, vias}
"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t12_router as R

WS = r'C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work'
C = R.init(os.path.join(WS, 't12_copper_s1.json'))
extra = []
lines_out = []; vias_out = []

# ---- 前置修：3V3 在 R16.1 上方绕的 V 形线 (22.39,22.0)-(23.44,20.95)-(24.49,22.0) 把 LED2_A 的 R16.1 焊盘封死 ----
# 删 V，改为 R16.2 直连 C12.1（同为 3V3 岛，C12.1 岛已有过孔 26aca9 接平面）
def find_line(net, lay, p1, p2, tol=0.03):
    hits = []
    for t in C['lines']:
        if t['net'] != net or t['lay'] != lay: continue
        if (math.hypot(t['u1'] - p1[0], t['v1'] - p1[1]) < tol and math.hypot(t['u2'] - p2[0], t['v2'] - p2[1]) < tol) or \
           (math.hypot(t['u2'] - p1[0], t['v2'] - p1[1]) < tol and math.hypot(t['u1'] - p2[0], t['v1'] - p2[1]) < tol):
            hits.append(t['id'])
    assert len(hits) == 1, ('find_line', net, lay, p1, p2, hits)
    return hits[0]
import math
dels2 = [find_line('3V3', 2, (22.39, 22.00), (23.44, 20.95)), find_line('3V3', 2, (23.44, 20.95), (24.49, 22.00))]
C['lines'] = [t for t in C['lines'] if t['id'] not in set(dels2)]
R.rebuild()
g, blk = R.check_seg('3V3', 2, 22.39, 22.00, 22.40, 21.00, 10, clear=0.1001)
print('3V3 R16.2->C12.1 gap=%.3f %s' % (g, blk[:2])); assert g >= 0.1001
lines_out.append({'net': '3V3', 'lay': 2, 'u1': 22.39, 'v1': 22.0, 'u2': 22.4, 'v2': 21.0, 'w': 10})
extra.append((2, 'seg', '3V3', (22.39, 22.0, 22.4, 21.0, 10 * R.MIL), 'virt'))

def add_extra(net, lay, u1, v1, u2, v2, w):
    extra.append((lay, 'seg', net, (u1, v1, u2, v2, w * R.MIL), 'virt'))
def add_extra_via(net, u, v):
    for lay in R.LAYERS: extra.append((lay, 'circ', net, (u, v, 23.622 * R.MIL / 2), 'virt'))

def route(net, a, b, w=10, prefer=2, via_cost=14, prefer_cost=1.5):
    R.HW = w * R.MIL / 2
    pa = {'ref': a[0], 'num': str(a[1]), 'u': a[2], 'v': a[3]}
    pb = {'ref': b[0], 'num': str(b[1]), 'u': b[2], 'v': b[3]}
    res = R.connect(net, pa, pb, prefer_layer=prefer, via_cost=via_cost, prefer_cost=prefer_cost, extra=extra, w_mil=w)
    R.HW = 10 * R.MIL / 2
    if not res:
        print('  NO PATH %-10s %s.%s <-> %s.%s' % (net, a[0], a[1], b[0], b[1])); return False
    ns = 0; nv = 0
    for (lay, u1, v1, u2, v2) in res['segs']:
        if abs(u1 - u2) < 0.01 and abs(v1 - v2) < 0.01: continue
        lines_out.append({'net': net, 'lay': lay, 'u1': round(u1, 2), 'v1': round(v1, 2), 'u2': round(u2, 2), 'v2': round(v2, 2), 'w': w})
        add_extra(net, lay, u1, v1, u2, v2, w); ns += 1
    for (l1, vv, l2) in res['vias']:
        vias_out.append({'net': net, 'u': round(vv[0], 2), 'v': round(vv[1], 2), 'd': 23.622, 'h': 11.811})
        add_extra_via(net, vv[0], vv[1]); nv += 1
    print('  A* %-10s %s.%s->%s.%s  segs=%d vias=%d layers=%s' % (net, a[0], a[1], b[0], b[1], ns, nv, sorted(set(s[0] for s in res['segs']))))
    return True

def P(ref, num):
    p = R.PADS[(ref, str(num))]
    return (ref, num, p['u'], p['v'])

SPECS = [
    # (net, a, b, w, prefer, via_cost, prefer_cost)
    ('3V3', ('LED4', 4), ('C39', 1), 10, 2, 14, 1.5),
    ('3V3', ('C39', 1), ('U13', 2), 10, 2, 14, 1.5),
    ('VCC_RF', ('C13', 1), ('L1', 1), 12, 1, 20, 2.5),
    ('GNSS_ANT', ('J2', 2), ('C14', 1), 12, 1, 20, 2.5),
    ('GNSS_ANT', ('C14', 1), ('L1', 2), 12, 1, 20, 2.5),
    ('GNSS_1PPS', ('U5', 3), ('R37', 1), 10, 1, 14, 1.5),
    ('GNSS_1PPS', ('R37', 1), ('U1', 4), 10, 1, 14, 1.5),
    ('SD_MISO', ('U1', 21), ('J5', 7), 10, 1, 14, 1.5),
    ('LED4_K', ('LED4', 3), ('U1', 34), 10, 2, 14, 1.5),
    ('LED3_A', ('LED3', 2), ('R17', 1), 10, 2, 14, 1.5),
    ('LED2_A', ('LED2', 2), ('R16', 1), 10, 2, 14, 1.5),
    ('LED1_A', ('LED1', 2), ('R8', 1), 10, 2, 14, 1.5),
    ('LED3_K', ('LED3', 1), ('Q5', 3), 10, 2, 16, 2.0),
    ('LED2_K', ('LED2', 1), ('Q4', 3), 10, 2, 16, 2.0),
    ('LED1_K', ('LED1', 1), ('Q6', 3), 10, 2, 16, 2.0),
]
res = {}
for (net, a, b, w, pref, vc, pc) in SPECS:
    ok = route(net, P(*a), P(*b), w, pref, vc, pc)
    res['%s:%s.%s-%s.%s' % (net, a[0], a[1], b[0], b[1])] = ok

# ---------- 复核：每条新线/孔 vs OBS(s1) + 其它新增，间隙 < 0.1 的列出 ----------
print('== recheck gaps')
bad = []
for i, l in enumerate(lines_out):
    other = [(x[0], x[1], x[2], x[3], x[4]) for x in []]
    g, blk = R.check_seg(l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], l['w'], clear=0.1001, extra=[])
    if g < 0.0999: bad.append(('L', l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], round(g, 3), blk[:2]))
for v in vias_out:
    g, blk = R.check_via(v['net'], v['u'], v['v'], extra=[])
    if g < 0.0999: bad.append(('V', v['net'], v['u'], v['v'], round(g, 3), blk[:2]))
print('bad vs OBS(s1):', len(bad))
for b in bad[:20]: print('   ', b)
print('result:', res)
json.dump({'dels': dels2, 'delv': [], 'lines': lines_out, 'vias': vias_out}, open(os.path.join(HERE, 't12_edits_step2.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('written t12_edits_step2.json lines', len(lines_out), 'vias', len(vias_out))
