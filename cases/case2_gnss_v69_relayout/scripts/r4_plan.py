# -*- coding: utf-8 -*-
"""R4 整版重排摆位表 + 焊盘级避碰校验（只读，不改工程）。"""
import json, math, collections, sys, os
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
DUMP = os.path.join(HERE, "dump_R4_now.json")

# ref -> (u, v, rot_eda)
PLACE = {
    # --- 电源簇（B 面左中） ---
    'U3': (6.0, 21.5, 0), 'L2': (11.4, 21.5, 90),
    'C19': (5.0, 18.2, 90), 'C20': (8.0, 18.2, 90), 'C21': (11.0, 18.2, 90),
    'C1': (14.6, 19.0, 180), 'C5': (14.6, 21.6, 180), 'C34': (14.6, 24.2, 180), 'R7': (14.6, 26.6, 180),
    'C2': (17.3, 19.0, 180), 'C33': (17.3, 21.6, 180), 'C29': (17.3, 24.2, 180), 'R6': (17.3, 26.6, 180),
    'C4': (19.2, 19.0, 180), 'R5': (19.2, 21.6, 180),
    'U5': (10.45, 9.5, 270),
    # --- GNSS RF / IPX ---
    'J2': (1.6, 2.5, 270),
    'C14': (2.55, 15.4, 270), 'C13': (2.55, 12.6, 270), 'L1': (2.50, 13.8, 270),
    # --- GNSS 小件走廊 ---
    'FB1': (18.3, 2.0, 180), 'R14': (18.3, 4.5, 180), 'R15': (18.3, 6.5, 180),
    'R47': (18.3, 8.4, 180), 'R48': (18.3, 10.3, 180),
    'C15': (20.9, 1.8, 180), 'C16': (20.9, 4.6, 180), 'D4': (20.9, 8.2, 180), 'R9': (20.9, 11.6, 180),
    # --- 4G 区（板加宽到 74：U8 右移给 SIM 让位，右侧留 4mm 给 J4/C24/R45/R46） ---
    'U8': (62.5, 9.7, 90), 'J4': (72.35, 3.2, 270), 'C24': (72.0, 8.4, 180),
    'R45': (72.0, 11.3, 90), 'R46': (72.0, 13.8, 90), 'TP8': (72.5, 16.6, 90), 'TP9': (72.5, 19.1, 90),
    # --- SIM（4G 旁） ---
    'J3': (48.5, 10.9, 90),
    # --- 中下 / 底边 ---
    'U4': (43.5, 32.0, 90), 'F1': (42.3, 32.2, 0), 'J1': (36.0, 31.35, -90), 'J6': (17.5, 34.8, 90),
    # --- 传感器（B 面左上安静区） ---
    'U13': (11.5, 7.8, 180), 'C37': (14.8, 7.8, 90), 'C38': (14.8, 9.4, 90),
    'U12': (18.8, 4.8, 0), 'C35': (20.9, 3.3, 180), 'C36': (20.9, 6.2, 90),
    'C8': (22.3, 6.6, 180), 'R10': (22.3, 8.9, 180), 'R11': (43.6, 19.5, 180),
    # --- 靠近 U9 ---
    'C22': (21.8, 24.0, 180), 'R26': (21.8, 27.2, 180),
    # --- SIM 槽位让出的既有小件（移到顶条/近负载） ---
    'R19': (44.3, 2.0, 90), 'R20': (46.5, 2.0, 90), 'C17': (48.9, 2.0, 90), 'R51': (51.4, 2.0, 90), 'R52': (53.4, 2.0, 90),
    'R33': (67.4, 28.6, 90),
}

def main():
    v = json.load(open(DUMP, encoding='utf-8'))['value']
    if isinstance(v, str): v = json.loads(v)
    comp = {c[0]: c for c in v['comps']}      # [ref, v, u, rot, layer, fp]
    pads = collections.defaultdict(list)
    for p in v['pads']: pads[p['ref']].append(p)

    def newpad(p, ref):
        nu, nv, nrot = PLACE[ref]
        c = comp[ref]; ou, ov, orot = c[2], c[1], c[3]
        d = math.radians(nrot - orot); co, si = math.cos(d), math.sin(d)
        du, dv = p['u'] - ou, p['v'] - ov
        return dict(num=p['num'], net=p['net'] or '', ref=ref,
                    u=nu + du * co - dv * si, v=nv + du * si + dv * co,
                    pad=p['pad'], rot=(p.get('rot') or 0) + (nrot - orot))

    def lays_of(ref, num):
        if ref == 'J6' or (ref == 'J1' and str(num) in ('13', '14', '15', '16')): return {1, 2}
        return {comp[ref][4]}
    allpads = []
    for ref, ps in pads.items():
        if ref in PLACE:
            for p in ps:
                q = newpad(p, ref); q['lays'] = lays_of(ref, p['num']); allpads.append(q)
        else:
            for p in ps:
                allpads.append(dict(num=p['num'], net=p['net'] or '', ref=ref, u=p['u'], v=p['v'], pad=p['pad'], rot=p.get('rot') or 0, lays=lays_of(ref, p['num'])))

    def extent(p):
        pd = p['pad']
        if not isinstance(pd, list) or len(pd) < 3 or not isinstance(pd[1], (int, float)): return (0.6, 0.6)
        w, h = pd[1] * 0.0254, pd[2] * 0.0254
        r = float(p['rot']) % 180
        if abs(r - 90) < 1: return (w, h)
        return (h, w)

    def rect(p):
        eu, ev = extent(p)
        return (p['u'] - eu / 2, p['v'] - ev / 2, p['u'] + eu / 2, p['v'] + ev / 2)

    def rdist(a, b):
        dx = max(a[0] - b[2], b[0] - a[2], 0); dy = max(a[1] - b[3], b[1] - a[3], 0)
        return math.hypot(dx, dy)

    rects = [(p, rect(p)) for p in allpads]
    probs = []
    # 1) pair clearance + board bounds
    for i, (p, r) in enumerate(rects):
        if r[0] < -0.05 or r[2] > 74.05 or r[1] < -0.05 or r[3] > 36.15:
            probs.append(('EDGE', p['ref'], p['num'], p['net'], [round(x, 2) for x in r]))
    for i in range(len(rects)):
        pi, ri = rects[i]
        for j in range(i + 1, len(rects)):
            pj, rj = rects[j]
            if pi['ref'] == pj['ref']: continue
            if not (pi['lays'] & pj['lays']): continue
            if pi['net'] and pi['net'] == pj['net']: continue
            if ri[2] + 0.1 <= rj[0] or rj[2] + 0.1 <= ri[0] or ri[3] + 0.1 <= rj[1] or rj[3] + 0.1 <= ri[1]: continue
            d = rdist(ri, rj)
            if d < 0.0999:
                probs.append(('PADPAD', round(d, 3), '%s.%s[%s]' % (pi['ref'], pi['num'], pi['net']), '%s.%s[%s]' % (pj['ref'], pj['num'], pj['net']),
                              round(pi['u'], 2), round(pi['v'], 2), round(pj['u'], 2), round(pj['v'], 2)))
    # 2) new pads vs existing copper of non-affected nets
    moved = set(PLACE)
    affected = set()
    for ref in moved:
        for p in pads[ref]:
            if p['net']: affected.add(p['net'])
    oldlines = [l for l in v['lines'] if (l['net'] or '') not in affected]
    oldvias = [x for x in v['vias'] if (x['net'] or '') not in affected]
    def pt_seg(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
        if L == 0: return math.hypot(px - x1, py - y1)
        t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
        return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))
    def seg_rect(x1, y1, x2, y2, r):
        # sample + rect corner distances (approx)
        if (r[0] <= x1 <= r[2] and r[1] <= y1 <= r[3]) or (r[0] <= x2 <= r[2] and r[1] <= y2 <= r[3]): return 0.0
        edges = [(r[0], r[1], r[2], r[1]), (r[2], r[1], r[2], r[3]), (r[2], r[3], r[0], r[3]), (r[0], r[3], r[0], r[1])]
        return min(dist_seg(x1, y1, x2, y2, *e) for e in edges)
    def dist_seg(ax, ay, bx, by, cx, cy, dx, dy):
        def ccw(px, py, qx, qy, rx, ry): return (px - rx) * (qy - ry) - (py - ry) * (qx - rx)
        d1 = ccw(cx, cy, dx, dy, ax, ay); d2 = ccw(cx, cy, dx, dy, bx, by)
        d3 = ccw(ax, ay, bx, by, cx, cy); d4 = ccw(ax, ay, bx, by, dx, dy)
        if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)): return 0.0
        return min(pt_seg(ax, ay, cx, cy, dx, dy), pt_seg(bx, by, cx, cy, dx, dy),
                   pt_seg(cx, cy, ax, ay, bx, by), pt_seg(dx, dy, ax, ay, bx, by))
    for ref in moved:
        for p in pads[ref]:
            np_ = newpad(p, ref); r = rect(np_)
            lays = lays_of(ref, p['num'])
            for l in oldlines:
                if l['lay'] not in lays: continue
                if (l['net'] or '') == (np_['net'] or ''): continue
                g = seg_rect(l['u1'], l['v1'], l['u2'], l['v2'], r) - l['w'] * 0.0254 / 2
                if g < 0.0999:
                    probs.append(('NEWPAD-OLDTRACE', round(g, 3), '%s.%s[%s]' % (ref, p['num'], np_['net'].replace('_', '')), 'line %s L%d' % (l['net'], l['lay']), round(np_['u'], 2), round(np_['v'], 2)))
            for x in oldvias:
                if (x['net'] or '') == (np_['net'] or ''): continue
                dx = max(r[0] - x['u'], 0, x['u'] - r[2]); dy = max(r[1] - x['v'], 0, x['v'] - r[3])
                g = math.hypot(dx, dy) - x['d'] * 0.0254 / 2
                if g < 0.0999:
                    probs.append(('NEWPAD-OLDVIA', round(g, 3), '%s.%s[%s]' % (ref, p['num'], np_['net']), 'via %s' % x['net'], round(np_['u'], 2), round(np_['v'], 2)))
    print('moved refs', len(moved), 'affected nets', len(affected))
    print('problems', len(probs))
    cnt = collections.Counter(x[0] for x in probs)
    print(cnt)
    for x in probs[:80]: print(' ', x)
    json.dump({'place': PLACE, 'affected': sorted(affected)}, open(os.path.join(HERE, 'r4_plan.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
