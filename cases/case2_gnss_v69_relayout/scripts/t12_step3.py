# -*- coding: utf-8 -*-
"""T12 修复 Step3：修 step2 的 3V3 遗留（R16/R17 岛）+ GND 补孔
   基于 t12_copper_s2.json（WORK_RELAYOUT 当前落盘态）
   - 删 step2 错误直线 e6d78f (22.39,22.0)-(22.40,21.0)（C12.1 是 F 面焊盘，B 层直线没接到）
   - A*: 3V3 R16.2 → 过孔 26aca9 (22.88,20.26)  [层2]
   - A*: 3V3 R17.2 → 过孔 26aca9 (22.88,20.26)  [层2]（R17.2/R38.1 岛目前无平面连接）
   - 加 GND 过孔 (70.65,25.75)：LED4.2/C39.2 的 B 面 GND 铺铜被新 3V3 走线切开的补接（lab 已验证）
"""
import json, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import t12_router as R

WS = r'C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work'
C = R.init(os.path.join(WS, 't12_copper_s2.json'))
extra = []; lines_out = []; vias_out = []; dels = []

def add_extra(net, lay, u1, v1, u2, v2, w):
    extra.append((lay, 'seg', net, (u1, v1, u2, v2, w * R.MIL), 'virt'))
def add_extra_via(net, u, v):
    for lay in R.LAYERS: extra.append((lay, 'circ', net, (u, v, 23.622 * R.MIL / 2), 'virt'))

# find the bad line e6d78f: 3V3 lay2 (22.39,22.0)-(22.40,21.0)
hits = [t['id'] for t in C['lines'] if t['net'] == '3V3' and t['lay'] == 2 and abs(t['u1'] - 22.39) < 0.02 and abs(t['v1'] - 22.0) < 0.02 and abs(t['u2'] - 22.40) < 0.02 and abs(t['v2'] - 21.0) < 0.02]
print('bad line hits:', hits)
assert len(hits) == 1
dels = hits
C['lines'] = [t for t in C['lines'] if t['id'] not in set(dels)]
R.rebuild()

R.comp_face['__V26__'] = 2
def route(net, pa, pb, w=10, prefer=2, via_cost=14, prefer_cost=1.5):
    res = R.connect(net, pa, pb, prefer_layer=prefer, via_cost=via_cost, prefer_cost=prefer_cost, extra=extra, w_mil=w)
    if not res:
        print('  NO PATH', net, pa, pb); return False
    ns = 0; nv = 0
    for (lay, u1, v1, u2, v2) in res['segs']:
        if abs(u1 - u2) < 0.01 and abs(v1 - v2) < 0.01: continue
        lines_out.append({'net': net, 'lay': lay, 'u1': round(u1, 2), 'v1': round(v1, 2), 'u2': round(u2, 2), 'v2': round(v2, 2), 'w': w})
        add_extra(net, lay, u1, v1, u2, v2, w); ns += 1
    for (l1, vv, l2) in res['vias']:
        vias_out.append({'net': net, 'u': round(vv[0], 2), 'v': round(vv[1], 2), 'd': 23.622, 'h': 11.811}); add_extra_via(net, vv[0], vv[1]); nv += 1
    print('  A* %-6s %s -> %s: segs=%d vias=%d layers=%s' % (net, (pa['ref'], pa['num']), (pb['ref'], pb['num']), ns, nv, sorted(set(s[0] for s in res['segs']))))
    return True

def P(ref, num):
    p = R.PADS[(ref, str(num))]; return {'ref': ref, 'num': str(num), 'u': p['u'], 'v': p['v']}
V26 = {'ref': '__V26__', 'num': 'x', 'u': 22.88, 'v': 20.26}
ok1 = route('3V3', P('R16', 2), V26)
ok2 = route('3V3', P('R17', 2), V26, via_cost=20, prefer_cost=2.5)
print('ok', ok1, ok2)

# GND via near LED4.2
vias_out.append({'net': 'GND', 'u': 70.65, 'v': 25.75, 'd': 23.622, 'h': 11.811})

# recheck gaps
bad = []
for l in lines_out:
    g, blk = R.check_seg(l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], l['w'], clear=0.1001, extra=[])
    if g < 0.0999: bad.append(('L', l['net'], l['lay'], l['u1'], l['v1'], l['u2'], l['v2'], round(g, 3), blk[:2]))
for v in vias_out:
    g, blk = R.check_via(v['net'], v['u'], v['v'], extra=[])
    if g < 0.0999: bad.append(('V', v['net'], v['u'], v['v'], round(g, 3), blk[:2]))
print('bad:', len(bad))
for b in bad[:10]: print('   ', b)
json.dump({'dels': dels, 'delv': [], 'lines': lines_out, 'vias': vias_out}, open(os.path.join(HERE, 't12_edits_step3.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('written t12_edits_step3.json dels', len(dels), 'lines', len(lines_out), 'vias', len(vias_out))
