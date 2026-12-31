# -*- coding: utf-8 -*-
"""R4 (after U7 move): 修 19 间距 + 补 NC，输入 dump_R4_p4.json，输出 final_edits_r4.json"""
import sys, json, math, time
sys.path.insert(0, '.')
import r4_router as R

OUT = sys.argv[1] if len(sys.argv) > 1 else 'final_edits_r4.json'
C = R.init('dump_R4_p4.json')
PAD = {(p['ref'], str(p['num'])): p for p in C['pads']}
DEL_L = set(); DEL_V = set()
NEW_L = []; NEW_V = []; EXTRA = []; LOG = []
_cnt = [0]


def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)


def rm_net(net):
    for l in C['lines']:
        if l['net'] == net and not str(l['id']).startswith('nw'): DEL_L.add(l['id'])
    for v in C['vias']:
        if v['net'] == net and not str(v['id']).startswith('nv'): DEL_V.add(v['id'])


def commit_rm():
    C['lines'] = [l for l in C['lines'] if l['id'] not in DEL_L]
    C['vias'] = [v for v in C['vias'] if v['id'] not in DEL_V]
    R.C = C; R.rebuild()


def add_line(net, lay, u1, v1, u2, v2, w):
    if abs(u1 - u2) < 0.01 and abs(v1 - v2) < 0.01: return
    rec = dict(net=net, lay=lay, u1=round(u1, 2), v1=round(v1, 2), u2=round(u2, 2), v2=round(v2, 2), w=int(w))
    NEW_L.append(rec)
    _cnt[0] += 1
    C['lines'].append(dict(rec, id='nw%05d' % _cnt[0]))
    EXTRA.append((lay, 'seg', net, (u1, v1, u2, v2, w * R.MIL), 'virt'))


def add_via(net, u, v):
    NEW_V.append(dict(net=net, u=round(u, 2), v=round(v, 2), d=23.622, h=11.811))
    _cnt[0] += 1
    C['vias'].append(dict(net=net, u=round(u, 2), v=round(v, 2), d=23.622, h=11.811, id='nv%05d' % _cnt[0]))
    for lay in R.LAYERS:
        EXTRA.append((lay, 'circ', net, (u, v, 23.622 * R.MIL / 2), 'virt'))


def res_take(net, res, w):
    if not res: return False
    for (lay, u1, v1, u2, v2) in res['segs']:
        add_line(net, lay, u1, v1, u2, v2, w)
    for (l1, vv, l2) in res['vias']:
        add_via(net, vv[0], vv[1])
    return True


def conn(net, a, b, w, via_cost=20, prefer=None):
    pa = PAD[a] if isinstance(a, tuple) else a
    pb = PAD[b] if isinstance(b, tuple) else b
    t = time.time()
    res = R.connect(net, pa, pb, prefer_layer=prefer, via_cost=via_cost, extra=EXTRA, w_mil=w)
    if res is None:
        log('  FAIL %-13s %s -> %s (%.1fs)' % (net, a if isinstance(a, tuple) else 'pt', b if isinstance(b, tuple) else 'pt', time.time() - t))
        return False
    res_take(net, res, w)
    log('  ok   %-13s %s -> %s w%d segs %d vias %d (%.1fs)' % (net, a if isinstance(a, tuple) else 'pt', b if isinstance(b, tuple) else 'pt', w, len(res['segs']), len(res['vias']), time.time() - t))
    return True


def fake(ref, u, v, net):
    return dict(ref=ref, num='_', u=u, v=v, net=net, pad=['RECT', 12, 12, 0], rot=0)


def autofix(net, w, rounds=10, via_cost=18, prefer=None):
    t = time.time()
    res, extra = R.auto_fix(net, max_rounds=rounds, extra=EXTRA, prefer_layer=prefer, via_cost=via_cost, prefer_cost=1.5, w_mil=w, verbose=True)
    EXTRA[:] = extra
    for l in res['lines']:
        rec = dict(net=l['net'], lay=l['lay'], u1=round(l['u1'], 2), v1=round(l['v1'], 2), u2=round(l['u2'], 2), v2=round(l['v2'], 2), w=int(l['w']))
        NEW_L.append(rec); _cnt[0] += 1
        C['lines'].append(dict(rec, id='nw%05d' % _cnt[0]))
    for v in res['vias']:
        add_via(v['net'], v['u'], v['v'])
    log('  autofix %-13s w%d lines %d vias %d (%.1fs)' % (net, w, len(res['lines']), len(res['vias']), time.time() - t))
    return res


# ============ A. 修 19 处间距 ============
log('--- A1 GND stubs near J1 slots')
gnd_del = [((39.22, 28.8), (39.22, 29.78)), ((40.26, 29.78), (39.22, 29.78)), ((32.77, 28.8), (32.77, 29.78)), ((31.74, 29.78), (32.77, 29.78))]
for l in C['lines']:
    if l['net'] != 'GND' or l['lay'] != 1: continue
    p1 = (round(l['u1'], 2), round(l['v1'], 2)); p2 = (round(l['u2'], 2), round(l['v2'], 2))
    for a, b in gnd_del:
        if (p1 == a and p2 == b) or (p1 == b and p2 == a):
            DEL_L.add(l['id']); log('  del GND line', p1, p2, l['id'])
log('--- A2/A3/A4/A5/A6 delete')
DEL_L.add('fe96546bd8eee8d1')                     # VSYS over U3.15
rm_net('SW_L2'); rm_net('VUSB'); rm_net('SIM_CLK')  # bad slot crossings
for id_ in ['509926636e1ab20e', '07d434ab4b4f7266', '1abf4e12551c2457']:  # PWR_EN over SW1 slot
    if any(l['id'] == id_ for l in C['lines']): DEL_L.add(id_)
    if any(v['id'] == id_ for v in C['vias']): DEL_V.add(id_)
commit_rm()


def find_gnd_via(pu, pv, name):
    for rr in [x * 0.15 for x in range(3, 16)]:
        for k in range(12):
            ang = math.radians(k * 30)
            u = round(pu + rr * math.cos(ang), 2); v = round(pv + rr * math.sin(ang), 2)
            if not (0.5 < u < 73.5 and 0.5 < v < 35.6): continue
            wv, bl = R.check_via('GND', u, v, extra=EXTRA)
            if wv < 0.14: continue
            ws, bs = R.check_seg('GND', 1, pu, pv, u, v, 10.0, extra=EXTRA)
            if ws < 0.12: continue
            add_line('GND', 1, pu, pv, u, v, 10); add_via('GND', u, v)
            log('  %s: pad(%.2f,%.2f) -> via(%.2f,%.2f) r=%.2f viaClear %.2f segClear %.2f' % (name, pu, pv, u, v, rr, wv, ws))
            return True
    log('  %s: NO clear via found!' % name); return False


find_gnd_via(39.22, 28.8, 'J1.B1A12')
if not find_gnd_via(32.77, 28.8, 'J1.A1B12'):
    ok = conn('GND', ('J1', 'A1B12'), ('C27', '2'), 10)
    if not ok: conn('GND', ('J1', 'A1B12'), ('C28', '2'), 10)
find_gnd_via(49.65, 8.75, 'U7.2')

def route_retry(net, a, b, w):
    for vc, pref in [(18, None), (26, None), (10, None), (14, 2), (14, 16), (14, 17), (14, 18), (8, 1)]:
        if conn(net, a, b, w, via_cost=vc, prefer=pref): return True
    return False


def route_retry(net, a, b, w):
    for vc, pref in [(18, None), (26, None), (10, None), (14, 2), (14, 16), (14, 17), (14, 18), (8, 1)]:
        if conn(net, a, b, w, via_cost=vc, prefer=pref): return True
    return False


log('--- phase 1: local/crossing nets first')
P1 = [('LED3_K', ('Q5', '3'), ('LED3', '1'), 10),
      ('4G_RXD_1V8', ('U8', '17'), ('U9', '4'), 10),
      ('GNSS_TXD_1V8', ('R48', '1'), ('U8', '28'), 10),
      ('4G_TXD_1V8', ('U8', '18'), ('U9', '5'), 10),
      ('SD_MISO', ('U1', '21'), ('J5', '7'), 10),
      ('VCCA_1V8', ('C22', '1'), ('U9', '3'), 12),
      ('VCCA_1V8', ('U9', '3'), ('U8', '24'), 12),
      ('Q1_G', ('R1', '2'), ('R2', '1'), 10),
      ('Q1_G', ('Q1', '1'), ('R1', '2'), 10),
      ('NET_ST', ('U8', '16'), ('R36', '1'), 10),
      ('LED1_K', ('Q6', '3'), ('LED1', '1'), 10),
      ('LED2_K', ('Q4', '3'), ('LED2', '1'), 10),
      ('LED4_K', ('U1', '34'), ('LED4', '3'), 10),
      ('LED1_A', ('R8', '1'), ('LED1', '2'), 10),
      ('LED3_A', ('R17', '1'), ('LED3', '2'), 10),
      ('LED2_A', ('R16', '1'), ('LED2', '2'), 10)]
for net, a, b, w in P1:
    if not route_retry(net, a, b, w): log('  %%P1FAIL%%', net, a, b)

log('--- phase 2')
conn('VSYS', ('U3', '1'), fake('U3', 7.53, 25.98, 'VSYS'), 14, via_cost=30)
if not route_retry('VSYS', ('R45', '1'), ('R46', '1'), 10): autofix('VSYS', 10)
if not route_retry('VSYS', ('D1', '1'), ('R45', '1'), 10): autofix('VSYS', 10)
autofix('SW_L2', 14)
autofix('PWR_EN', 10)
autofix('VUSB', 12, rounds=8)
autofix('SIM_CLK', 10)
autofix('BAT+', 12)
autofix('CHRG', 10)
autofix('CHG_PROG', 10)
conn('4G_ANT', ('U8', '35'), ('C24', '1'), 12)
conn('4G_ANT_RF', ('C24', '2'), ('J4', '2'), 12)
autofix('4G_BOOT', 10)
autofix('4G_RESET', 10)
for net, w in [('IO0', 10), ('LCD_SCLK', 10),
               ('LCD_MOSI', 10), ('SD_CS', 10), ('USB_DP', 10)]:
    autofix(net, w)
conn('USB_MOD_DP', ('U8', '59'), ('TP8', '1'), 10)
conn('USB_MOD_DM', ('U8', '60'), ('TP9', '1'), 10)
conn('USB_MOD_VBUS', ('U8', '61'), ('TP10', '1'), 10)

log('--- 3V3 islands')
conn('3V3', ('J5', '4'), ('C39', '1'), 12)
conn('3V3', ('C39', '1'), ('LED4', '4'), 12)
conn('3V3', ('C39', '1'), ('R40', '2'), 12)
conn('3V3', ('R40', '2'), ('R52', '1'), 12)

json.dump({'dels': sorted(DEL_L | DEL_V), 'lines': NEW_L, 'vias': NEW_V}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
log('=== TOTAL dels %d lines %d vias %d -> %s' % (len(DEL_L | DEL_V), len(NEW_L), len(NEW_V), OUT))
open('r4_fix.log', 'w', encoding='utf-8').write('\n'.join(LOG))
