# -*- coding: utf-8 -*-
"""T12 自动补线器（自包含，不改动旧 planner/astar 脚本）：
   - 读 copper dump json（work_dump_copper.js 输出: {pads,lines,vias,comps}）
   - 每网络并查集连通分量（pad/line/via 几何相接）
   - 对未连通网络，用 0.25mm 栅格 A*（6 层：1,2,15,16,17,18）连接最近的 pad 对，输出 edits {lines,vias}
   用法（库）: import t12_router as R; R.init(copper_json_path); comps = R.net_components('KEY2')
   命令行: python t12_router.py <copper.json> [net1 net2 ...]  → 打印各网连通分量数
"""
import json, math, heapq, sys, os
import numpy as np

MIL = 0.0254
S = 39.3701
LAYERS = [1, 2, 15, 16, 17, 18]
THT = {'J6'}   # J6 排针全部通孔；J1 只有 13/14/15/16 是槽孔通孔（见 is_tht）
def is_tht(p):
    return p['ref'] in THT or (p['ref'] == 'J1' and str(p['num']) in ('13', '14', '15', '16'))
HOLE_RHO = [  # R9: J3 (69.84,25.05,0.5),(60.84,33.35,0.4); SW1 (64,33.7),(67,33.7); J5 moved down 0.45 -> (45.65,33.25),(53.65,33.25); J1 pegs
    (69.84, 25.05, 0.50), (60.84, 33.35, 0.40),
    (64.00, 33.70, 0.45), (67.00, 33.70, 0.45),
    (45.65, 33.25, 0.50), (53.65, 33.25, 0.50),
    (38.98, 30.25, 0.65), (33.02, 30.25, 0.65),
]
# J1 Type-C 4 个槽孔(13-16)：焊盘 OVAL 2.1x1.0mm，沿 u 方向
SLOT_RECTS = [  # (u0,v0,u1,v1)
    (30.60, 29.19, 32.76, 30.25), (39.24, 29.19, 41.40, 30.25),
    (30.60, 33.37, 32.76, 34.43), (39.24, 33.37, 41.40, 34.43),
]

C = None
OBS = None
comp_face = {}
PADS = {}
HOLES = [(h[0], h[1], h[2]) for h in HOLE_RHO]


def pad_extents(p):
    pd = p['pad']; rot = float(p.get('rot') or 0) % 180
    if len(pd) < 3 or not isinstance(pd[1], (int, float)):
        return (0.6, 0.6)
    a, b = pd[1] * MIL, pd[2] * MIL
    if abs(rot - 90) < 1:
        return (a, b)
    return (b, a)


_POLY_CACHE = {}


def _dec_poly(tok):
    """epcb2 path -> [(x,y)] in EDA mil absolute coords."""
    if not tok or len(tok) < 2 or not isinstance(tok[0], (int, float)):
        return []
    pts = [(float(tok[0]), float(tok[1]))]; i = 2; cmd = 'L'
    while i < len(tok):
        t = tok[i]
        if isinstance(t, str): cmd = t; i += 1; continue
        if cmd == 'ARC':
            if i + 2 >= len(tok): break
            x, y = float(tok[i + 1]), float(tok[i + 2]); i += 3
        else:
            if i + 1 >= len(tok): break
            x, y = float(tok[i]), float(tok[i + 1]); i += 2
        pts.append((x, y))
    return pts


def poly_bbox(p):
    key = (p['ref'], str(p['num']), p['u'], p['v'])
    if key in _POLY_CACHE: return _POLY_CACHE[key]
    pts = _dec_poly(p['pad'][1])
    us = [-y / S for x, y in pts]; vs = [36.1 - (x - 500) / S for x, y in pts]
    bb = (min(us), min(vs), max(us), max(vs))
    _POLY_CACHE[key] = bb
    return bb


def rect_of(p):
    pd = p['pad']
    if isinstance(pd, list) and pd and pd[0] == 'POLYGON':
        return poly_bbox(p)
    eu, ev = pad_extents(p)
    return (p['u'] - eu / 2, p['v'] - ev / 2, p['u'] + eu / 2, p['v'] + ev / 2)


def init(copper_path):
    global C, OBS, comp_face, PADS
    raw = json.load(open(copper_path, encoding='utf-8'))
    v = raw.get('value', raw)
    if isinstance(v, str):
        v = json.loads(v)
    C = v
    rebuild()
    return C


def rebuild():
    global OBS, comp_face, PADS
    comp_face = {c[0]: c[4] for c in C['comps']}     # 1=F, 2=B
    PADS = {(p['ref'], str(p['num'])): p for p in C['pads']}
    OBS = {l: [] for l in LAYERS}
    for p in C['pads']:
        r = rect_of(p)
        face = comp_face.get(p['ref'], 1)
        lays = LAYERS if is_tht(p) else [face]
        onet = p['net'] if p['net'] else '__NC__'
        for l in lays:
            OBS[l].append(('rect', onet, r, 'P:%s.%s' % (p['ref'], p['num'])))
    for t in C['lines']:
        if t['lay'] in OBS:
            OBS[t['lay']].append(('seg', t['net'], (t['u1'], t['v1'], t['u2'], t['v2'], t['w'] * MIL), 'L:' + t['id'][-6:]))
    for vv in C['vias']:
        r = vv['d'] / 2 * MIL
        for l in OBS:
            OBS[l].append(('circ', vv['net'], (vv['u'], vv['v'], r), 'V:' + vv['id'][-6:]))
    for rr in SLOT_RECTS:
        for l in OBS:
            OBS[l].append(('rect', '__HOLE__', rr, 'SLOT'))


# ---------- geometry ----------
def pt_seg(px, py, x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
    if L == 0: return math.hypot(px - x1, py - y1)
    t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
    return math.hypot(px - (x1 + t * dx), py - (y1 + t * dy))


def seg_seg(a, b):
    x1, y1, x2, y2 = a; x3, y3, x4, y4 = b
    def ccw(ax, ay, bx, by, cx, cy): return (ax - cx) * (by - cy) - (ay - cy) * (bx - cx)
    d1 = ccw(x3, y3, x4, y4, x1, y1); d2 = ccw(x3, y3, x4, y4, x2, y2)
    d3 = ccw(x1, y1, x2, y2, x3, y3); d4 = ccw(x1, y1, x2, y2, x4, y4)
    if ((d1 > 0) != (d2 > 0)) and ((d3 > 0) != (d4 > 0)): return 0.0
    return min(pt_seg(x1, y1, x3, y3, x4, y4), pt_seg(x2, y2, x3, y3, x4, y4),
               pt_seg(x3, y3, x1, y1, x2, y2), pt_seg(x4, y4, x1, y1, x2, y2))


def pt_rect(px, py, r):
    dx = max(r[0] - px, 0, px - r[2]); dy = max(r[1] - py, 0, py - r[3])
    return math.hypot(dx, dy)


def seg_rect(x1, y1, x2, y2, r):
    if (r[0] <= x1 <= r[2] and r[1] <= y1 <= r[3]) or (r[0] <= x2 <= r[2] and r[1] <= y2 <= r[3]): return 0.0
    edges = [(r[0], r[1], r[2], r[1]), (r[2], r[1], r[2], r[3]), (r[2], r[3], r[0], r[3]), (r[0], r[3], r[0], r[1])]
    return min(seg_seg((x1, y1, x2, y2), e) for e in edges)


def check_seg(net, layer, u1, v1, u2, v2, w_mil=10.0, clear=0.10, extra=()):
    hw = w_mil * MIL / 2; worst = 1e9; blocks = []
    for (hx, hy, hr) in HOLES:
        g = pt_seg(hx, hy, u1, v1, u2, v2) - hr - hw
        if g < worst: worst = g
        if g < clear: blocks.append((round(g, 3), 'HOLE', None))
    items = [(k, on, gm, lab) for l in (layer,) for (k, on, gm, lab) in OBS.get(l, [])]
    items += [(it[1], it[2], it[3], it[4]) for it in extra if it[0] == layer]
    for kind, on, geom, lab in items:
        if on == net: continue
        if kind == 'seg':
            g = seg_seg((u1, v1, u2, v2), geom[:4]) - hw - geom[4] / 2
        elif kind == 'circ':
            g = pt_seg(geom[0], geom[1], u1, v1, u2, v2) - hw - geom[2]
        else:
            g = seg_rect(u1, v1, u2, v2, geom) - hw
        if g < worst: worst = g
        if g < clear: blocks.append((round(g, 3), lab, on))
    blocks.sort()
    return worst, blocks


def check_via(net, u, v, d_mil=23.622, clear=0.10, extra=()):
    r = d_mil * MIL / 2; worst = 1e9; blocks = []
    for (hx, hy, hr) in HOLES:
        g = math.hypot(u - hx, v - hy) - r - hr
        if g < worst: worst = g
        if g < clear: blocks.append((round(g, 3), 'HOLE', None))
    for layer in LAYERS:
        for kind, on, geom, lab in list(OBS.get(layer, [])) + [(it[1], it[2], it[3], it[4]) for it in extra if it[0] == layer]:
            if on == net: continue
            if kind == 'seg':
                g = pt_seg(u, v, geom[0], geom[1], geom[2], geom[3]) - r - geom[4] / 2
            elif kind == 'circ':
                g = math.hypot(u - geom[0], v - geom[1]) - r - geom[2]
            else:
                g = pt_rect(u, v, geom) - r
            if g < worst: worst = g
            if g < clear: blocks.append((round(g, 3), lab, layer))
    blocks.sort()
    return worst, blocks


# ---------- connectivity ----------
class DSU:
    def __init__(self): self.p = {}
    def add(self, a): self.p.setdefault(a, a)
    def find(self, a):
        self.p.setdefault(a, a)
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]; a = self.p[a]
        return a
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb: self.p[ra] = rb


def net_items(net):
    pads = [p for p in C['pads'] if (p['net'] or '') == net]
    lines = [t for t in C['lines'] if t['net'] == net]
    vias = [v for v in C['vias'] if v['net'] == net]
    return pads, lines, vias


def net_components(net):
    """返回该网连通分量列表，每个分量 = {'pads':[...], 'lines':[...], 'vias':[...]}"""
    pads, lines, vias = net_items(net)
    d = DSU()
    P = lambda i: ('p', i); Ln = lambda i: ('l', i); V = lambda i: ('v', i)
    for i in range(len(pads)): d.add(P(i))
    for i in range(len(lines)): d.add(Ln(i))
    for i in range(len(vias)): d.add(V(i))
    # pad-pad overlap (same face or THT)
    for i in range(len(pads)):
        ri = rect_of(pads[i]); fi = set(LAYERS if is_tht(pads[i]) else [comp_face.get(pads[i]['ref'], 1)])
        for j in range(i + 1, len(pads)):
            fj = set(LAYERS if is_tht(pads[j]) else [comp_face.get(pads[j]['ref'], 1)])
            if not (fi & fj): continue
            rj = rect_of(pads[j])
            if seg_rect(pads[j]['u'], pads[j]['v'], pads[j]['u'], pads[j]['v'], ri) == 0 or pt_rect(pads[i]['u'], pads[i]['v'], rj) == 0:
                if _rect_touch(ri, rj, 0.02): d.union(P(i), P(j))
    for i, pd in enumerate(pads):
        ri = rect_of(pd); lays = set(LAYERS if is_tht(pd) else [comp_face.get(pd['ref'], 1)])
        for j, t in enumerate(lines):
            if t['lay'] not in lays: continue
            if seg_rect(t['u1'], t['v1'], t['u2'], t['v2'], ri) <= 0.02: d.union(P(i), Ln(j))
        for j, v in enumerate(vias):
            if pt_rect(v['u'], v['v'], ri) <= 0.03: d.union(P(i), V(j))
    for i, t in enumerate(lines):
        for j in range(i + 1, len(lines)):
            t2 = lines[j]
            if t2['lay'] != t['lay']: continue
            if seg_seg((t['u1'], t['v1'], t['u2'], t['v2']), (t2['u1'], t2['v1'], t2['u2'], t2['v2'])) <= 0.02: d.union(Ln(i), Ln(j))
        for j, v in enumerate(vias):
            if pt_seg(v['u'], v['v'], t['u1'], t['v1'], t['u2'], t['v2']) <= 0.02: d.union(Ln(i), V(j))
    for i in range(len(vias)):
        for j in range(i + 1, len(vias)):
            if math.hypot(vias[i]['u'] - vias[j]['u'], vias[i]['v'] - vias[j]['v']) <= 0.03: d.union(V(i), V(j))
    groups = {}
    for i in range(len(pads)): groups.setdefault(d.find(P(i)), {'pads': [], 'lines': [], 'vias': []})['pads'].append(pads[i])
    for i in range(len(lines)): groups.setdefault(d.find(Ln(i)), {'pads': [], 'lines': [], 'vias': []})['lines'].append(lines[i])
    for i in range(len(vias)): groups.setdefault(d.find(V(i)), {'pads': [], 'lines': [], 'vias': []})['vias'].append(vias[i])
    return list(groups.values())


def _rect_touch(a, b, tol=0.02):
    dx = max(a[0] - b[2], b[0] - a[2], 0); dy = max(a[1] - b[3], b[1] - a[3], 0)
    return math.hypot(dx, dy) <= tol


# ---------- A* ----------
U0, U1_, V0, V1_ = 0.4, 71.6, 0.5, 35.6
RES = 0.25
NU = int((U1_ - U0) / RES) + 1; NV = int((V1_ - V0) / RES) + 1
CLEAR = 0.108; HW = 10 * MIL / 2
VIA_R = 23.622 * MIL / 2
LIDX = {l: i for i, l in enumerate(LAYERS)}
UU, VV = np.meshgrid(U0 + np.arange(NU) * RES, V0 + np.arange(NV) * RES, indexing='ij')


def build_blocked(net, extra=(), hw=None):
    hw = HW if hw is None else hw
    block = {l: np.zeros((NU, NV), bool) for l in LAYERS}
    vmask = np.zeros((NU, NV), bool)
    for (hx, hy, hr) in HOLES:
        d = np.hypot(UU - hx, VV - hy) - hr
        m = d < CLEAR + hw
        for l in LAYERS: block[l] |= m
        vmask |= (d < 0.10 + VIA_R)
    items = []
    for l in LAYERS:
        for kind, on, geom, lab in OBS.get(l, []):
            if on == net: continue
            items.append((l, kind, on, geom, lab))
    for it in extra:
        if it[2] == net: continue
        items.append(it)
    for l, kind, on, geom, lab in items:
        if kind == 'seg':
            x1, y1, x2, y2, ow = geom
            if max(x1, x2) < U0 - 2 or min(x1, x2) > U1_ + 2 or max(y1, y2) < V0 - 2 or min(y1, y2) > V1_ + 2: continue
            need = CLEAR + hw + ow / 2
            iu0 = max(0, int((min(x1, x2) - need - U0) / RES)); iu1 = min(NU, int((max(x1, x2) + need - U0) / RES) + 2)
            iv0 = max(0, int((min(y1, y2) - need - V0) / RES)); iv1 = min(NV, int((max(y1, y2) + need - V0) / RES) + 2)
            if iu1 <= iu0 or iv1 <= iv0: continue
            su = UU[iu0:iu1, iv0:iv1]; sv = VV[iu0:iu1, iv0:iv1]
            dx, dy = x2 - x1, y2 - y1; L = dx * dx + dy * dy
            if L == 0: d = np.hypot(su - x1, sv - y1)
            else:
                t = np.clip(((su - x1) * dx + (sv - y1) * dy) / L, 0, 1)
                d = np.hypot(su - (x1 + t * dx), sv - (y1 + t * dy))
            if l in LIDX: block[l][iu0:iu1, iv0:iv1] |= (d < need)
            vmask[iu0:iu1, iv0:iv1] |= (d < 0.10 + VIA_R + ow / 2)
        elif kind == 'circ':
            cx, cy, r = geom
            need = CLEAR + hw + r
            iu0 = max(0, int((cx - need - U0) / RES)); iu1 = min(NU, int((cx + need - U0) / RES) + 2)
            iv0 = max(0, int((cy - need - V0) / RES)); iv1 = min(NV, int((cy + need - V0) / RES) + 2)
            if iu1 <= iu0 or iv1 <= iv0: continue
            d = np.hypot(UU[iu0:iu1, iv0:iv1] - cx, VV[iu0:iu1, iv0:iv1] - cy)
            if l in LIDX: block[l][iu0:iu1, iv0:iv1] |= (d < need)
            vmask[iu0:iu1, iv0:iv1] |= (d < 0.10 + VIA_R + r)
        else:
            x0, y0, x1, y1 = geom
            need = CLEAR + hw
            iu0 = max(0, int((x0 - need - U0) / RES)); iu1 = min(NU, int((x1 + need - U0) / RES) + 2)
            iv0 = max(0, int((y0 - need - V0) / RES)); iv1 = min(NV, int((y1 + need - V0) / RES) + 2)
            if iu1 <= iu0 or iv1 <= iv0: continue
            su = UU[iu0:iu1, iv0:iv1]; sv = VV[iu0:iu1, iv0:iv1]
            dx = np.maximum(np.maximum(x0 - su, 0), su - x1); dy = np.maximum(np.maximum(y0 - sv, 0), sv - y1)
            d = np.hypot(dx, dy)
            if l in LIDX: block[l][iu0:iu1, iv0:iv1] |= (d < need)
            vmask[iu0:iu1, iv0:iv1] |= (d < 0.10 + VIA_R)
    vblock = {l: vmask for l in LAYERS}
    return block, vblock


def r_in(iu, iv, r):
    x = U0 + iu * RES; y = V0 + iv * RES
    return r[0] - 0.02 <= x <= r[2] + 0.02 and r[1] - 0.02 <= y <= r[3] + 0.02


def connect(net, pa, pb, prefer_layer=None, via_cost=14, prefer_cost=1.5, extra=(), w_mil=10.0, octo=True):
    """pa,pb: pad dicts (u,v,ref). 返回 {'segs':[(lay,u1,v1,u2,v2)], 'vias':[(l1,(u,v),l2)]} 或 None"""
    hw = w_mil * MIL / 2.0
    block, vblock = build_blocked(net, extra, hw=hw)
    ua, va = pa['u'], pa['v']; ub, vb = pb['u'], pb['v']
    sua = min(NU - 1, max(0, int(round((ua - U0) / RES)))); sva = min(NV - 1, max(0, int(round((va - V0) / RES))))
    sub = min(NU - 1, max(0, int(round((ub - U0) / RES)))); svb = min(NV - 1, max(0, int(round((vb - V0) / RES))))
    sf = comp_face.get(pa['ref'], 1); ef = comp_face.get(pb['ref'], 1)
    if sf not in LAYERS: sf = 1
    if ef not in LAYERS: ef = 2
    # allow start/goal inside own pad: free all cells inside own pad rect (+0.03mm) on its layer
    def free_pad(l, r):
        i0 = max(0, int((r[0] - 0.05 - U0) / RES)); i1 = min(NU, int((r[2] + 0.05 - U0) / RES) + 1)
        j0 = max(0, int((r[1] - 0.05 - V0) / RES)); j1 = min(NV, int((r[3] + 0.05 - V0) / RES) + 1)
        for i in range(i0, i1):
            x = U0 + i * RES
            if x < r[0] - 0.03 or x > r[2] + 0.03: continue
            for j in range(j0, j1):
                y = V0 + j * RES
                if r[1] - 0.03 <= y <= r[3] + 0.03: block[l][i, j] = False
    free_pad(sf, rect_of(pa)); free_pad(ef, rect_of(pb))
    for l in LAYERS:
        if l != sf and block[l][sua, sva] and not (r_in(sua, sva, rect_of(pa))): block[l][sua, sva] = True
        if l != ef and block[l][sub, svb] and not (r_in(sub, svb, rect_of(pb))): block[l][sub, svb] = True
    # A*
    def heur(iu, iv):
        dx = abs(iu - sub); dy = abs(iv - svb)
        if octo: return max(dx, dy) + 0.41421356 * min(dx, dy)
        return dx + dy
    DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
    if octo: DIRS = DIRS + ((1, 1), (1, -1), (-1, 1), (-1, -1))
    pq = []; dist = {}; par = {}
    st = (sf, sua, sva); dist[st] = 0
    heapq.heappush(pq, (heur(sua, sva), 0, st))
    goal = None
    while pq:
        f, c, cur = heapq.heappop(pq)
        if c > dist.get(cur, 1e18): continue
        l, iu, iv = cur
        if iu == sub and iv == svb and l == ef: goal = cur; break
        for du, dv in DIRS:
            jiu, jiv = iu + du, iv + dv
            if not (0 <= jiu < NU and 0 <= jiv < NV): continue
            if block[l][jiu, jiv]: continue
            if du != 0 and dv != 0:
                if block[l][iu + du, iv] or block[l][iu, iv + dv]: continue
                step = 1.41421356
            else:
                step = 1.0
            ew = prefer_cost if (prefer_layer is not None and l != prefer_layer) else 0
            nc = c + step + ew; ns = (l, jiu, jiv)
            if nc < dist.get(ns, 1e18):
                dist[ns] = nc; par[ns] = cur
                heapq.heappush(pq, (nc + heur(jiu, jiv), nc, ns))
        if not vblock[l][iu, iv]:
            for l2 in LAYERS:
                if l2 == l or vblock[l2][iu, iv]: continue
                nc = c + via_cost + (4 if (prefer_layer is not None and l2 != prefer_layer and l != prefer_layer) else 0)
                ns = (l2, iu, iv)
                if nc < dist.get(ns, 1e18):
                    dist[ns] = nc; par[ns] = cur
                    heapq.heappush(pq, (nc + heur(iu, iv), nc, ns))
    if goal is None: return None
    path = [goal]
    cur = goal
    while cur in par: cur = par[cur]; path.append(cur)
    path.reverse()
    segs = []; vias = []
    def mm(iu, iv): return (round(U0 + iu * RES, 2), round(V0 + iv * RES, 2))
    cur_l, cu, cv = path[0]; rs = (cu, cv); last = (cu, cv); dir_ = None
    for k in range(1, len(path)):
        l, iu, iv = path[k]
        if l != cur_l:
            if last != rs: segs.append((cur_l, *mm(*rs), *mm(*last)))
            vias.append((cur_l, mm(*last), l)); cur_l = l; rs = (iu, iv); last = (iu, iv); dir_ = None; continue
        d = (iu - last[0], iv - last[1])
        if dir_ is not None and d != dir_:
            segs.append((cur_l, *mm(*rs), *mm(*last))); rs = last
        dir_ = d; last = (iu, iv)
    if last != rs: segs.append((cur_l, *mm(*rs), *mm(*last)))
    # snap endpoints to pad centers when first/last seg on that face layer
    if segs:
        l, x1, y1, x2, y2 = segs[0]
        if l == sf: segs[0] = (l, round(ua, 2), round(va, 2), x2, y2)
        else: segs.insert(0, (sf, round(ua, 2), round(va, 2), round(ua, 2), round(va, 2)))
        l, x1, y1, x2, y2 = segs[-1]
        if l == ef:
            segs[-1] = (l, x1, y1, round(ub, 2), round(vb, 2))
        else:
            segs.append((ef, x2, y2, round(ub, 2), round(vb, 2)))
    return {'segs': segs, 'vias': vias}


def auto_fix(net, max_rounds=6, extra=None, prefer_layer=None, via_cost=14, prefer_cost=1.5, w_mil=10.0, verbose=True):
    """对 net 自动连接各分量，返回 edits {'lines':[...], 'vias':[...]}"""
    extra = list(extra or [])
    lines_out = []; vias_out = []
    for _ in range(max_rounds):
        comps = net_components_with_extra(net, extra, lines_out, vias_out)
        if len(comps) <= 1: break
        # pick closest pad pair between different components (by euclid)
        best = None
        for i in range(len(comps)):
            for j in range(i + 1, len(comps)):
                for pa in comps[i]['pads']:
                    for pb in comps[j]['pads']:
                        d = math.hypot(pa['u'] - pb['u'], pa['v'] - pb['v'])
                        if best is None or d < best[0]: best = (d, pa, pb)
        if best is None: break
        _, pa, pb = best
        res = connect(net, pa, pb, prefer_layer=prefer_layer, via_cost=via_cost, prefer_cost=prefer_cost, extra=extra, w_mil=w_mil)
        if res is None:
            if verbose: print('  NO PATH', net, pa['ref'], pa['num'], '->', pb['ref'], pb['num'])
            break
        for (lay, u1, v1, u2, v2) in res['segs']:
            if abs(u1 - u2) < 0.01 and abs(v1 - v2) < 0.01: continue
            lines_out.append({'net': net, 'lay': lay, 'u1': u1, 'v1': v1, 'u2': u2, 'v2': v2, 'w': int(round(w_mil))})
            extra.append((lay, 'seg', net, (u1, v1, u2, v2, w_mil * MIL), 'virt'))
        for (l1, vv, l2) in res['vias']:
            vias_out.append({'net': net, 'u': vv[0], 'v': vv[1], 'd': 23.622, 'h': 11.811})
            for lay in LAYERS:
                extra.append((lay, 'circ', net, (vv[0], vv[1], 23.622 * MIL / 2), 'virt'))
        if verbose: print('  %s %s.%s -> %s.%s  segs %d vias %d' % (net, pa['ref'], pa['num'], pb['ref'], pb['num'], len(res['segs']), len(res['vias'])))
    return {'lines': lines_out, 'vias': vias_out}, extra


def net_components_with_extra(net, extra, lines_out, vias_out):
    """把刚补的线/孔计入后重新算连通分量（直接修改全局 C 的副本太重：临时把 lines_out/vias_out 当额外 items 参与 union）。"""
    # 临时合并进 C
    n0 = len(C['lines']); v0 = len(C['vias'])
    C['lines'] = C['lines'] + [dict(l, id='virt%04d' % k) for k, l in enumerate(lines_out)]
    C['vias'] = C['vias'] + [dict(v, id='virtv%04d' % k) for k, v in enumerate(vias_out)]
    try:
        comps = net_components(net)
    finally:
        C['lines'] = C['lines'][:n0]; C['vias'] = C['vias'][:v0]
    return comps


if __name__ == '__main__':
    cp = sys.argv[1]
    init(cp)
    nets = sys.argv[2:] or sorted(set((p['net'] or '') for p in C['pads']) - {''})
    bad = 0
    for n in nets:
        pads, lines, vias = net_items(n)
        if not pads and not lines: continue
        comps = net_components(n)
        if len(comps) > 1:
            bad += 1
            print('%-14s comps=%d pads=%d lines=%d vias=%d  sizes=%s' % (n, len(comps), len(pads), len(lines), len(vias), sorted([len(c['pads']) for c in comps], reverse=True)[:8]))
    print('nets with >1 component:', bad)
