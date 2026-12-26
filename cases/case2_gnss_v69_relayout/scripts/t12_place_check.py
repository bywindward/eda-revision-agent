# -*- coding: utf-8 -*-
"""T12 布局目标离线校验（只读，不碰工程）：
   - 用 copper_now.json + t12_geom.json 计算移动后各焊盘新位置（rl 变化）、丝印框
   - 检查: 同面焊盘间距 < 0.15mm、越出板框(72x36.1)、焊盘/丝印 与其它件丝印框重叠
   目标坐标表在 MOVES；执行前先跑本脚本确认 0 冲突。
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
BW, BL = 36.1, 72.0
MOVES = {
    # ref: (u, v, rl)   face 不变
    'U1':  (33.0, 11.1, 180),
    'TP1': (4.6, 30.6, 0), 'TP2': (6.6, 30.6, 0), 'TP3': (8.6, 30.6, 0), 'TP4': (10.6, 30.6, 0),
    'TP5': (12.6, 30.6, 0), 'TP6': (14.6, 30.6, 0), 'TP7': (16.6, 30.6, 0),
    'LED1': (70.6, 16.2, 90), 'LED2': (70.6, 19.1, 90), 'LED3': (70.6, 22.0, 90),
    'LED4': (70.2, 25.0, 0), 'C39': (67.1, 25.55, 0),
    'U12': (57.0, 29.0, 270), 'C37': (59.9, 27.6, 0), 'C35': (59.9, 29.0, 0), 'C36': (59.9, 30.4, 0),
    'U13': (64.0, 29.0, 90), 'C38': (66.9, 27.8, 0),
    'J3': (16.0, 28.8, 90),
}

g = json.load(open(os.path.join(HERE, 't12_geom.json'), encoding='utf-8'))
b = json.loads(json.load(open(os.path.join(HERE, 'copper_now.json'), encoding='utf-8'))['value'])
comps = {c[0]: c for c in b['comps']}      # [ref, v, u, rb, layer, fp]
def rot(x, y, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    return (x * c + y * s, -x * s + y * c)

def dims(p):
    sh = p['pad']
    if not isinstance(sh[1], (int, float)):
        return None
    w = sh[1] / 39.3701; h = sh[2] / 39.3701
    if 45 < (p.get('rot') or 0) % 180 < 135: w, h = h, w
    return w, h

pads_new = []
for p in b['pads']:
    ref, num = p['ref'], p['num']
    face = 'F' if comps[ref][4] == 1 else 'B'
    u, v, rotp = p['u'], p['v'], p.get('rot') or 0
    if ref in MOVES:
        nu, nv, nrl = MOVES[ref]
        orl = (comps[ref][3] - 90) % 360
        du, dv = u - comps[ref][2], v - comps[ref][1]
        lx, ly = rot(du, dv, -orl)
        dx, dy = rot(lx, ly, nrl)
        u, v = nu + dx, nv + dy
        rotp = (rotp + (nrl - orl)) % 180
    d = dims(p)
    if d:
        w, h = d
        if 45 < rotp % 180 < 135: w, h = h, w
    else:
        w = h = 1.0
    pads_new.append({'ref': ref, 'num': str(num), 'net': p.get('net') or '', 'face': face, 'u': u, 'v': v, 'w': w, 'h': h, 'dims': d is not None})

# 1) pads outside board
out_b = [p for p in pads_new if p['u'] - p['w'] / 2 < 0.0999 or p['u'] + p['w'] / 2 > BL - 0.0999 or p['v'] - p['h'] / 2 < 0.0999 or p['v'] + p['h'] / 2 > BW - 0.0999]
print('== pads nearer than 0.1mm to board edge (72.0 x 36.1):', len(out_b))
for p in out_b:
    print('   %-4s %-3s net=%-10s u %.2f..%.2f v %.2f..%.2f' % (p['ref'], p['num'], p['net'], p['u'] - p['w'] / 2, p['u'] + p['w'] / 2, p['v'] - p['h'] / 2, p['v'] + p['h'] / 2))

# 2) pad-pad gaps same face (report gaps < 0.2 involving a moved ref or < 0.1 overall)
def gap(a, b):
    du = max(abs(a['u'] - b['u']) - a['w'] / 2 - b['w'] / 2, 0)
    dv = max(abs(a['v'] - b['v']) - a['h'] / 2 - b['h'] / 2, 0)
    return math.hypot(du, dv)
print('== pad-pad gap < 0.12mm (same face, any nets):')
n = 0
for i in range(len(pads_new)):
    for j in range(i + 1, len(pads_new)):
        a, c = pads_new[i], pads_new[j]
        if a['face'] != c['face']: continue
        if a['ref'] == 'U1' and c['ref'] == 'U1': continue
        gg = gap(a, c)
        if gg < 0.12:
            if a['ref'] in MOVES or c['ref'] in MOVES or gg < 0.095:
                n += 1; print('   gap %.3f  %s.%s(%s) @(%.2f,%.2f)  <->  %s.%s(%s) @(%.2f,%.2f)' % (gg, a['ref'], a['num'], a['net'], a['u'], a['v'], c['ref'], c['num'], c['net'], c['u'], c['v']))
print('   total', n)

# 3) silk bbox overlaps (moved comps silk bbox vs all other same-face silk bbox)
def sbox(ref):
    c = g['comps'][ref]
    if c['silk'] is None:
        # TP etc: use pad bbox
        ps = [p for p in pads_new if p['ref'] == ref]
        return [min(p['u'] - p['w'] / 2 for p in ps), min(p['v'] - p['h'] / 2 for p in ps), max(p['u'] + p['w'] / 2 for p in ps), max(p['v'] + p['h'] / 2 for p in ps)]
    x0, y0, x1, y1 = c['silk']
    if ref in MOVES:
        nu, nv, nrl = MOVES[ref]
        orl = (comps[ref][3] - 90) % 360
        # rotate bbox corners by delta
        d = nrl - orl
        pts = []
        for (u, v) in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]:
            lx, ly = rot(u - c['u'], v - c['v'], -orl)
            dx, dy = rot(lx, ly, nrl)
            pts.append((nu + dx, nv + dy))
        x0 = min(p[0] for p in pts); x1 = max(p[0] for p in pts); y0 = min(p[1] for p in pts); y1 = max(p[1] for p in pts)
    return [x0, y0, x1, y1]

print('== silk bbox overlaps involving moved comps (same face):')
m = 0
for r1 in MOVES:
    f1 = 'F' if comps[r1][4] == 1 else 'B'
    a = sbox(r1)
    for r2 in g['comps']:
        if r2 == r1: continue
        if ('F' if comps[r2][4] == 1 else 'B') != f1: continue
        c = sbox(r2)
        ox = min(a[2], c[2]) - max(a[0], c[0]); oy = min(a[3], c[3]) - max(a[1], c[1])
        if ox > 0.05 and oy > 0.05:
            m += 1; print('   %-4s [%.2f,%.2f]-[%.2f,%.2f]  x  %-4s [%.2f,%.2f]-[%.2f,%.2f]  overlap %.2f x %.2f' % (r1, a[0], a[1], a[2], a[3], r2, c[0], c[1], c[2], c[3], ox, oy))
print('   total', m)

# 4) new holes / distances to L2, U8, etc for U12/U13
for ref in ('U12', 'U13'):
    nu, nv, _ = MOVES[ref]
    d_l2 = math.hypot(nu - 6.5, nv - 15.8)
    d_u8 = math.hypot(nu - 11.5, nv - 11.9)
    d_u3 = math.hypot(nu - 14.0, nv - 7.0)
    d_bt = min(math.hypot(nu - 2.4, nv - 33.6), math.hypot(nu - 2.4, nv - 28.0))
    d_u1 = math.hypot(nu - 33.0, nv - 11.1)
    print('== %s @(%.1f,%.1f): dist L2 %.1f  U8center %.1f  U3 %.1f  BT %.1f  U1 %.1f' % (ref, nu, nv, d_l2, d_u8, d_u3, d_bt, d_u1))
print('== J3 new holes:', [(round(11.84, 2), round(25.66 - 1.2, 2)), (round(20.15, 2), round(34.66 - 1.2, 2))])

# 5) holes: J5 NPTH (54.5,21.95) r0.8 & (54.5,29.95) r0.8 ; SW1 (62.5,31.8),(65.5,31.8) r0.75 ; J3 moved holes (11.84,24.46),(20.15,33.46) r0.5/0.4
HOLES=[('J5a',54.5,21.95,0.8),('J5b',54.5,29.95,0.8),('SW1a',62.5,31.8,0.75),('SW1b',65.5,31.8,0.75),('J3a',11.84,24.46,0.5),('J3b',20.15,33.46,0.4)]
print('== moved pads vs NPTH holes (gap < 0.3mm):')
nh=0
for p in pads_new:
    if p['ref'] not in MOVES: continue
    for (hn,hu,hv,hr) in HOLES:
        du=max(abs(p['u']-hu)-p['w']/2,0); dv=max(abs(p['v']-hv)-p['h']/2,0)
        g=math.hypot(du,dv)-hr
        if g<0.3: nh+=1; print('   gap %.2f  %s.%s @(%.2f,%.2f) <-> hole %s (%.2f,%.2f,r%.2f)'%(g,p['ref'],p['num'],p['u'],p['v'],hn,hu,hv,hr))
print('   total',nh)
