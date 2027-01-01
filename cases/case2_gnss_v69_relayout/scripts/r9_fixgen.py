# -*- coding: utf-8 -*-
"""R9 通用修复器：读 dump + diag(DRC)，删违规线/孔，用 45° 八方向 A* 重连受影响网络。
用法: python r9_fixgen.py dump.json diag.json edits_out.json log.txt
"""
import json, sys, math, time, collections, importlib.util

spec = importlib.util.spec_from_file_location('R', 'r9_router.py')
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)

dump_p, diag_p, out_p, log_p = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else 'r9_fixgen.log'
C = R.init(dump_p)
D = json.loads(json.load(open(diag_p, encoding='utf-8'))['value'])
LOG = []; FAIL = []
def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)

LINES = {l['id']: l for l in C['lines']}
VIAS = {v['id']: v for v in C['vias']}
DEL_L = set(); DEL_V = set()
AFFECT = set()
PLANE = {'GND'}

def pick_del(obj):
    t = obj.get('t')
    if t == 'L' and obj.get('id') in LINES: return ('L', obj['id'])
    if t == 'V' and obj.get('id') in VIAS: return ('V', obj['id'])
    return None

# ---- 1. spacing violations -> delete one copper object
viol = D.get('viol', [])
log('violations', len(viol), 'D.by', D.get('by'))
for v in viol:
    a, b = v.get('a', {}), v.get('b', {})
    ta, tb = a.get('t'), b.get('t')
    # 先删线（优先不同网络的线），其次过孔
    cand = None
    if ta == 'L' and a.get('id') in LINES: cand = ('L', a['id'])
    elif tb == 'L' and b.get('id') in LINES: cand = ('L', b['id'])
    elif ta == 'V' and a.get('id') in VIAS: cand = ('V', a['id'])
    elif tb == 'V' and b.get('id') in VIAS: cand = ('V', b['id'])
    if cand is None:
        log('  UNFIXED(viol)', v.get('et'), v.get('rn'), 'a', ta, a.get('ref'), a.get('num'), a.get('net'), 'b', tb, b.get('ref'), b.get('num'), b.get('net'))
        FAIL.append(('viol-pad', v.get('et'), a.get('ref'), a.get('num'), b.get('ref'), b.get('num')))
        continue
    kind, oid = cand
    if kind == 'L':
        if oid in DEL_L: continue
        DEL_L.add(oid); l = LINES[oid]; AFFECT.add(l['net'])
        log('  del L %-12s L%-2d w%-2d (%s,%s)-(%s,%s) [%s/%s md%s]' % (l['net'], l['lay'], l['w'], l['u1'], l['v1'], l['u2'], l['v2'], v.get('et'), v.get('rn'), v.get('md')))
    else:
        if oid in DEL_V: continue
        DEL_V.add(oid); x = VIAS[oid]; AFFECT.add(x['net'])
        log('  del V %-12s (%s,%s) [%s/%s]' % (x['net'], x['u'], x['v'], v.get('et'), v.get('rn')))

# ---- NC nets into affected
for v in D.get('nc', []):
    for side in ('a', 'b'):
        n = (v.get(side) or {}).get('net')
        if n: AFFECT.add(n)
log('affected(pre):', sorted(AFFECT))

C['lines'] = [l for l in C['lines'] if l['id'] not in DEL_L]
C['vias'] = [v for v in C['vias'] if v['id'] not in DEL_V]
R.C = C; R.rebuild()

# ---- 2. remove dead padless copper of affected non-plane nets
for net in list(AFFECT):
    if net in PLANE: continue
    for comp in R.net_components(net):
        if len(comp['pads']) == 0:
            for l in comp['lines']: DEL_L.add(l['id'])
            for x in comp['vias']: DEL_V.add(x['id'])
            log('  dead copper %-12s lines%d vias%d' % (net, len(comp['lines']), len(comp['vias'])))
C['lines'] = [l for l in C['lines'] if l['id'] not in DEL_L]
C['vias'] = [v for v in C['vias'] if v['id'] not in DEL_V]
R.C = C; R.rebuild()

# ---- 3. reconnection helpers
NEW_L = []; NEW_V = []
def add_line(net, lay, u1, v1, u2, v2, w=10):
    u1, v1, u2, v2 = round(u1, 2), round(v1, 2), round(u2, 2), round(v2, 2)
    if abs(u1 - u2) < 0.005 and abs(v1 - v2) < 0.005: return
    rec = dict(net=net, lay=lay, u1=u1, v1=v1, u2=u2, v2=v2, w=w)
    NEW_L.append(rec); C['lines'].append(dict(rec, id='fx%05d' % len(NEW_L))); R.C = C; R.rebuild()
def add_via(net, u, v):
    u, v = round(u, 2), round(v, 2)
    for x in C['vias']:
        if x['net'] == net and math.hypot(x['u'] - u, x['v'] - v) < 0.05: return
    rec = dict(net=net, u=u, v=v, d=23.622, h=11.811)
    NEW_V.append(rec); C['vias'].append(dict(rec, id='fv%05d' % len(NEW_V))); R.C = C; R.rebuild()

def pad_proxy(net, u, v, lay, ref='__X'):
    R.comp_face[ref] = lay
    return dict(ref=ref, num='t', net=net, u=round(u, 2), v=round(v, 2), pad=['RECT', 1, 1, 0], rot=0)

def comp_points(comp):
    pts = []
    for l in comp['lines']:
        pts.append((l['lay'], l['u1'], l['v1'], 'line')); pts.append((l['lay'], l['u2'], l['v2'], 'line'))
    for v in comp['vias']:
        for lay in (1, 2): pts.append((lay, v['u'], v['v'], 'via'))
    for p in comp['pads']:
        face = R.comp_face.get(p['ref'], 1)
        lays = R.LAYERS if R.is_tht(p) else [face]
        for lay in lays: pts.append((lay, p['u'], p['v'], 'pad'))
    # dedupe
    seen = set(); out = []
    for q in pts:
        k = (q[0], round(q[1], 2), round(q[2], 2))
        if k in seen: continue
        seen.add(k); out.append(q)
    return out

def connect_comps(net, ca, cb, tag=''):
    w = 7.5 if net in ('IMU_SDA', 'IMU_SCL', 'IMU_CAP', 'USB_DP', 'USB_DM', 'USB_MOD_DP', 'USB_MOD_DM') else 10
    pa_pts = comp_points(ca); pb_pts = comp_points(cb)
    cands = []
    for (sl, su, sv, sk) in pa_pts:
        for (tl, tu, tv, tk) in pb_pts:
            cands.append((math.hypot(su - tu, sv - tv), sl, su, sv, tl, tu, tv))
    cands.sort()
    tried = 0
    for (d, sl, su, sv, tl, tu, tv) in cands:
        if tried >= 8: break
        tried += 1
        if d < 0.05:
            if sl == tl:
                rec = dict(net=net, lay=sl, u1=round(su, 2), v1=round(sv, 2), u2=round(tu, 2), v2=round(tv, 2), w=w)
                if abs(rec['u1'] - rec['u2']) > 0.005 or abs(rec['v1'] - rec['v2']) > 0.005:
                    add_line(net, sl, su, sv, tu, tv, w); log('  tiny', net, tag); return True
                continue
            # cross-layer at same point -> via
            wv, _ = R.check_via(net, su, sv)
            if wv > 0.09:
                add_via(net, su, sv); log('  crossvia', net, tag, (round(su, 2), round(sv, 2))); return True
            continue
        pa = None
        for p in ca['pads']:
            face = R.comp_face.get(p['ref'], 1)
            if abs(p['u'] - su) < 0.03 and abs(p['v'] - sv) < 0.03 and face == sl: pa = p; break
        if pa is None: pa = pad_proxy(net, su, sv, sl, '__S')
        pb = pad_proxy(net, tu, tv, tl, '__X')
        for vc, pref in [(14, None), (22, None), (14, tl), (14, 1), (14, 16), (26, None)]:
            t0 = time.time()
            res = R.connect(net, pa, pb, prefer_layer=pref, via_cost=vc, prefer_cost=1.5, extra=(), w_mil=w, octo=True)
            if res is not None:
                for (lay, u1, v1, u2, v2) in res['segs']:
                    if abs(u1 - u2) < 0.01 and abs(v1 - v2) < 0.01: continue
                    rec = dict(net=net, lay=lay, u1=round(u1, 2), v1=round(v1, 2), u2=round(u2, 2), v2=round(v2, 2), w=w)
                    NEW_L.append(rec); C['lines'].append(dict(rec, id='fx%05d' % len(NEW_L)))
                for (l1, vv, l2) in res['vias']:
                    if any(x['net'] == net and math.hypot(x['u'] - vv[0], x['v'] - vv[1]) < 0.05 for x in C['vias']): continue
                    rec = dict(net=net, u=round(vv[0], 2), v=round(vv[1], 2), d=23.622, h=11.811)
                    NEW_V.append(rec); C['vias'].append(dict(rec, id='fv%05d' % len(NEW_V)))
                R.C = C; R.rebuild()
                log('  ok %-12s %-10s L%d->L%d d%.2f segs%d vias%d (%.1fs)' % (net, tag, sl, tl, d, len(res['segs']), len(res['vias']), time.time() - t0))
                return True
    log('  FAIL %-12s %-10s best d%.2f' % (net, tag, cands[0][0] if cands else -1))
    FAIL.append(('conn', net, tag, round(cands[0][0], 2) if cands else -1))
    return False

# ---- 4. reconnect all components of affected nets
for net in sorted(AFFECT):
    if net in PLANE: continue
    for rnd in range(40):
        comps = R.net_components(net)
        if len(comps) <= 1: break
        best = None
        for i in range(len(comps)):
            pi = comp_points(comps[i])
            for j in range(i + 1, len(comps)):
                pj = comp_points(comps[j])
                for (l1, u1, v1, _) in pi:
                    for (l2, u2, v2, _) in pj:
                        d = math.hypot(u1 - u2, v1 - v2)
                        if best is None or d < best[0]: best = (d, i, j)
        if best is None: log('  NOPOINT', net); break
        _, i, j = best
        if not connect_comps(net, comps[i], comps[j], tag='r%d' % rnd):
            # 3V3 类平面网失败 -> 焊盘内/旁过孔兜底
            if net == '3V3':
                done = False
                for comp in (comps[i], comps[j]):
                    for p in comp['pads']:
                        face = R.comp_face.get(p['ref'], 1)
                        for rr in [0.0, 0.45, 0.55, 0.7]:
                            for k in range(24 if rr > 0 else 1):
                                ang = math.radians(k * 15)
                                u = round(p['u'] + rr * math.cos(ang), 2); v = round(p['v'] + rr * math.sin(ang), 2)
                                wv, _ = R.check_via('3V3', u, v)
                                if wv < 0.11: continue
                                if rr > 0:
                                    ws, _ = R.check_seg('3V3', face, p['u'], p['v'], u, v, 10.0)
                                    if ws < 0.10: continue
                                    add_line('3V3', face, p['u'], p['v'], u, v, 10)
                                add_via('3V3', u, v); log('  3V3 fallback via %s.%s (%s,%s)' % (p['ref'], p['num'], u, v)); done = True; break
                            if done: break
                        if done: break
                    if done: break
                if not done: break
            else:
                break
    else:
        log('  TOO MANY ROUNDS', net)

# ---- 5. 未删但原本就孤立的 NC 网可能不在 AFFECT? (NC 已加入 AFFECT)
log('== dels L %d V %d ; newL %d newV %d ; FAIL %d' % (len(DEL_L), len(DEL_V), len(NEW_L), len(NEW_V), len(FAIL)))
for f in FAIL: log('  FAIL', f)
json.dump({'dels': sorted(DEL_L | DEL_V), 'lines': NEW_L, 'vias': NEW_V}, open(out_p, 'w', encoding='utf-8'), ensure_ascii=False)
open(log_p, 'w', encoding='utf-8').write('\n'.join(LOG))
