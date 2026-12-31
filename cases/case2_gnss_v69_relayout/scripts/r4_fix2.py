# -*- coding: utf-8 -*-
"""R4 second-pass: 清残留 DRC（GND 残段/重复过孔/USB_DP 撞 J1 槽/3V3 孤岛/GNSS_TXD 缺线）"""
import sys, json, math, time
sys.path.insert(0, '.')
import r4_router as R

OUT = 'edits_fix2.json'
C = R.init('dump_R4_c1.json')
PAD = {(p['ref'], str(p['num'])): p for p in C['pads']}
DEL = set(); NEW_L = []; NEW_V = []; EXTRA = []; LOG = []
_cnt = [0]


def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)


def find_line(net, p1, p2, tol=0.05):
    for l in C['lines']:
        if l['net'] != net: continue
        a = (l['u1'], l['v1']); b = (l['u2'], l['v2'])
        if math.hypot(a[0]-p1[0], a[1]-p1[1]) < tol and math.hypot(b[0]-p2[0], b[1]-p2[1]) < tol: return l['id']
        if math.hypot(a[0]-p2[0], a[1]-p2[1]) < tol and math.hypot(b[0]-p1[0], b[1]-p1[1]) < tol: return l['id']
    return None


def find_via(net, u, v, tol=0.08):
    for x in C['vias']:
        if x['net'] == net and math.hypot(x['u']-u, x['v']-v) < tol: return x['id']
    return None


def add_line(net, lay, u1, v1, u2, v2, w):
    if abs(u1-u2) < 0.01 and abs(v1-v2) < 0.01: return
    rec = dict(net=net, lay=lay, u1=round(u1,2), v1=round(v1,2), u2=round(u2,2), v2=round(v2,2), w=int(w))
    NEW_L.append(rec); _cnt[0] += 1
    C['lines'].append(dict(rec, id='nw%05d' % _cnt[0]))
    EXTRA.append((lay, 'seg', net, (u1, v1, u2, v2, w*R.MIL), 'virt'))


def add_via(net, u, v):
    NEW_V.append(dict(net=net, u=round(u,2), v=round(v,2), d=23.622, h=11.811)); _cnt[0] += 1
    C['vias'].append(dict(net=net, u=round(u,2), v=round(v,2), d=23.622, h=11.811, id='nv%05d' % _cnt[0]))
    for lay in R.LAYERS: EXTRA.append((lay, 'circ', net, (u, v, 23.622*R.MIL/2), 'virt'))


def res_take(net, res, w):
    if not res: return False
    for (lay,u1,v1,u2,v2) in res['segs']: add_line(net, lay, u1, v1, u2, v2, w)
    for (l1,vv,l2) in res['vias']: add_via(net, vv[0], vv[1])
    return True


def conn(net, a, b, w, via_cost=18, prefer=None):
    pa = PAD[a] if isinstance(a, tuple) else a
    pb = PAD[b] if isinstance(b, tuple) else b
    res = R.connect(net, pa, pb, prefer_layer=prefer, via_cost=via_cost, extra=EXTRA, w_mil=w)
    if res is None:
        log('  FAIL', net, a if isinstance(a, tuple) else 'pt', '->', b if isinstance(b, tuple) else 'pt'); return False
    res_take(net, res, w)
    log('  ok', net, a if isinstance(a, tuple) else 'pt', '->', b if isinstance(b, tuple) else 'pt', 'w%d segs %d vias %d' % (w, len(res['segs']), len(res['vias'])))
    return True


def route_retry(net, a, b, w):
    for vc, pref in [(18,None),(26,None),(10,None),(14,2),(14,16),(14,17),(8,1)]:
        if conn(net, a, b, w, via_cost=vc, prefer=pref): return True
    return False


def rm_line(net, p1, p2):
    id_ = find_line(net, p1, p2)
    if id_: DEL.add(id_); log('  del line', net, p1, p2, id_)
    else: log('  line NOT FOUND', net, p1, p2)


def rm_via(net, u, v, tag=''):
    id_ = find_via(net, u, v)
    if id_: DEL.add(id_); log('  del via', net, (u, v), id_, tag)
    else: log('  via NOT FOUND', net, (u, v))


def commit():
    C['lines'] = [l for l in C['lines'] if l['id'] not in DEL]
    C['vias'] = [v for v in C['vias'] if v['id'] not in DEL]
    R.C = C; R.rebuild()


# ---- T1 GND stub near U7.6 ----
log('T1 GND stub (52.48,9.55)')
rm_line('GND', (52.48,9.55), (52.48,9.03))
rm_line('GND', (52.48,9.55), (53.03,9.00))
rm_via('GND', 52.48, 9.55, 'near U7.6')
# ---- T2 CHRG duplicate via ----
log('T2 CHRG dup via')
rm_via('CHRG', 49.65, 9.75, 'dup')
# ---- T3 3V3 old via near 56.32,15.2 ----
log('T3 3V3 old via (56.32,15.2)')
rm_via('3V3', 56.32, 15.2, 'old island via')
commit()

# ---- T4 VUSB via B move ----
log('T4 VUSB via at (60.4,7.0) move')
rm_line('VUSB', (60.40,7.00), (61.30,6.89))
rm_line('VUSB', (56.65,7.00), (60.40,7.00))
rm_via('VUSB', 60.40, 7.00, 'dup with 7.25')
commit()
# search new via near (60.4,6.85) with clearance from all (except own net VUSB ignored? check_via skips own net)
spot = None
for rr in [0.15*i for i in range(1, 9)]:
    for k in range(12):
        ang = math.radians(k*30)
        u = round(60.40 + rr*math.cos(ang), 2); v = round(6.95 + rr*math.sin(ang), 2)
        wv, bl = R.check_via('VUSB', u, v, extra=EXTRA)
        if wv < 0.14: continue
        w1, b1 = R.check_seg('VUSB', 16, 56.65, 7.00, u, v, 12.0, extra=EXTRA)
        w2, b2 = R.check_seg('VUSB', 2, u, v, 61.30, 6.89, 12.0, extra=EXTRA)
        if w1 < 0.12 or w2 < 0.12: continue
        spot = (u, v, wv, w1, w2); break
    if spot: break
log('  VUSB new via spot', spot)
if spot:
    add_via('VUSB', spot[0], spot[1])
    add_line('VUSB', 16, 56.65, 7.00, spot[0], spot[1], 12)
    add_line('VUSB', 2, spot[0], spot[1], 61.30, 6.89, 12)

# ---- T5 USB_DP reroute around J1 slots ----
log('T5 USB_DP reroute with slot keepouts')
for id_ in ['71fd2b3b7857a4f3','7455fc604a286071','1c3e1c0ccf1c7ade','d4bb49595f580299','f7c4ee5742b2fa44','b4f126af208a6f52','09297c3b455fe168','61ddb8b942ef32f9','c0bb298428b75ab7','9be6b30c433bf6a5','10a03652373a4194','9389428225ec896d','09ee93bb6e7f9ca0','69493614b1120c8d','8246964b36d0a513','6d41089103404219','368199dbb34019dd']:
    if any(l['id'] == id_ for l in C['lines']): DEL.add(id_)
    if any(v['id'] == id_ for v in C['vias']): DEL.add(id_)
commit()
# also remove any USB_DP lines not touching J1 pads and rely on erase-by-region: keep 3 FR lines near pads
for l in list(C['lines']):
    if l['net'] == 'USB_DP' and l['lay'] == 1 and l['u1'] > 29 and l['u2'] > 29 and l['v1'] > 30.5:
        pass
# add keepout rects (J1 slots 13/14 expanded)
KO = [(30.5, 29.15, 33.45, 31.2), (38.9, 29.15, 42.1, 31.2)]
for r in KO:
    for lay in R.LAYERS:
        EXTRA.append((lay, 'rect', '__KO__', r, 'KO'))
ok = route_retry('USB_DP', ('J1', 'A6'), ('U1', '14'), 10)
if not ok: log('  USB_DP FAIL')

# ---- T6 GND J1.A1B12 -> C27.2 without via near slot ----
log('T6 GND A1B12 -> C27.2 reroute')
# find & delete the GND segments of our previous attempt (near u31-33, v28-29.4, excluding old stubs)
for l in list(C['lines']):
    if l['net'] != 'GND' or l['lay'] not in (1, 2): continue
    if min(l['u1'], l['u2']) > 30.3 and max(l['u1'], l['u2']) < 33.2 and min(l['v1'], l['v2']) > 28.0 and max(l['v1'], l['v2']) < 29.6:
        if not (abs(l['u1']-l['u2']) < 0.01 and abs(l['v1']-l['v2']) < 0.01):
            # keep original FR GND lines near J1 pads (v < 28.8) - only delete ours (v >= 28.7 or via connected)
            if max(l['v1'], l['v2']) >= 28.75 and min(l['v1'], l['v2']) > 28.5:
                DEL.add(l['id']); log('  del gnd seg', l['id'], l['lay'], (l['u1'], l['v1']), (l['u2'], l['v2']))
rm_via('GND', 31.15, 28.75, 'near J1.13 slot')
commit()
for r in KO:
    pass
EXTRA.append((None, None, None, None, None)) if False else None
ok = route_retry('GND', ('J1', 'A1B12'), ('C27', '2'), 10)
if not ok: log('  GND A1B12 FAIL')

# ---- T7 3V3 islands ----
log('T7 3V3 islands reconnect')
if not route_retry('3V3', ('U11', '12'), ('C25', '1'), 12):
    log('  U11.12->C25 FAIL')
_done = False
for src in [('R11', '1'), ('R28', '1')]:
    for tgt in [('R52', '1'), ('U11', '12'), ('C12', '1')]:
        if route_retry('3V3', src, tgt, 12):
            _done = True; break
    if _done: break
if not _done: log('  R11/R28 island FAIL all targets')

# ---- T8 GNSS_TXD short link R47.2-R48.1 ----
log('T8 GNSS_TXD tie R47.2-R48.1')
add_line('GNSS_TXD_1V8', 1, 18.3, 8.91, 18.3, 9.79, 10)

json.dump({'dels': sorted(DEL), 'lines': NEW_L, 'vias': NEW_V}, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False)
log('=== TOTAL dels %d lines %d vias %d' % (len(DEL), len(NEW_L), len(NEW_V)))
open('r4_fix2.log', 'w', encoding='utf-8').write('\n'.join(LOG))
