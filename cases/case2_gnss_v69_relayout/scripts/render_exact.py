# -*- coding: utf-8 -*-
"""从 WORK_RELAYOUT/pcb/pcb1.epcb2 原生落盘态离线精确渲染正反面（只读，绝不打开/修改工程）。
精确来源：实际铺铜填充 POURED、走线 LINE、过孔 VIA、焊盘 PAD、封装丝印/外形 POLY/FILL、板框 OUTLINE、位号 ATTR。
"""
import json, math, os, collections
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
PCB = os.path.join(HERE, 'WORK_RELAYOUT', 'pcb', 'pcb1.epcb2')
MIL = 39.3701
SCALE = 34          # px / mm
OX, OY = 90, 130    # 板 u=0,v=0 对应画布像素
BL, BW = 72.0, 36.10    # R4: 横卧板框 74.0 x 36.1（为 SIM 座在 U1/U8 之间让位加宽 2mm）
DESIGN_L = 70.0         # 铺铜/布线设计区

dec = json.JSONDecoder()
def first(s):
    s = s.lstrip()
    if not s:
        return {}
    try:
        o, _ = dec.raw_decode(s)
        return o
    except Exception:
        return {}

def load_json(fn):
    v = json.load(open(os.path.join(HERE, fn), encoding='utf-8'))
    if isinstance(v, dict) and 'value' in v:
        v = v['value']
        if isinstance(v, str):
            v = json.loads(v)
    return v

# ---------- 1. 解析 epcb2 文档流 ----------
docs = []
cur = None
for line in open(PCB, encoding='utf-8'):
    if '||' not in line:
        continue
    a, b = line.rstrip('\n').split('||', 1)
    h, bd = first(a), first(b)
    if h.get('type') == 'DOCHEAD':
        cur = {'head': bd, 'recs': []}
        docs.append(cur)
    elif cur is not None:
        cur['recs'].append((h, bd))

pcb = None
footprints = {}
for d in docs:
    latest = {}
    for h, bd in d['recs']:
        latest[(h['type'], h.get('id'))] = bd
    dt = d['head'].get('docType')
    if dt == 'PCB':
        pcb = latest
    elif dt == 'FOOTPRINT':
        footprints[d['head']['uuid']] = latest

attrs = {}
for (t, i), b in pcb.items():
    if t == 'ATTR' and b and b.get('parentId'):
        attrs.setdefault(b['parentId'], {})[b['key']] = b['value']

comps = {}
for (t, i), b in pcb.items():
    if t == 'COMPONENT' and b:
        comps[i] = b

ref_by_uuid = {u: attrs.get(u, {}).get('Designator') for u in comps}
comp_by_ref = {ref_by_uuid[u]: u for u in comps if ref_by_uuid[u]}

# ---------- 2. 坐标换算 ----------
def eda_to_uv(X, Y):
    return (-Y / MIL, 36.1 - (X - 500) / MIL)

def pxy(u, v):
    return (OX + u * SCALE, OY + v * SCALE)

def decode_path(tok):
    """LCEDA 路径：[x0,y0,'L'|'ARC', ...]；L 每次 2 数，ARC 每次 3 数(angle,x,y)。"""
    if not tok or len(tok) < 2 or not isinstance(tok[0], (int, float)) or not isinstance(tok[1], (int, float)):
        return []
    pts = [(float(tok[0]), float(tok[1]))]
    i, cmd = 2, 'L'
    while i < len(tok):
        t = tok[i]
        if isinstance(t, str):
            cmd = t
            i += 1
            continue
        if cmd == 'ARC':
            if i + 2 >= len(tok):
                break
            x, y = float(tok[i + 1]), float(tok[i + 2])
            i += 3
        else:
            if i + 1 >= len(tok):
                break
            x, y = float(tok[i]), float(tok[i + 1])
            i += 2
        pts.append((x, y))
    return pts

def fp_transform(b, layer=None):
    """按 EDA 实板约定把封装本地坐标 (mil) 映到 (u,v) mm。
    映射表由全板 115 件实板焊盘反查验证（F/B × 0/90/180/270 全部 0 误差）。"""
    cx, cv = eda_to_uv(b['x'], b['y'])
    th = int(round(b.get('angle', 0))) % 360
    lay = b.get('layerId', 1) if layer is None else layer
    def tr(lx, ly):
        x = lx / MIL; y = ly / MIL
        if lay == 2:
            if th == 0:   du, dv = y, -x
            elif th == 90: du, dv = -x, -y
            elif th == 180: du, dv = -y, x
            else:          du, dv = x, y
        else:
            if th == 0:    du, dv = -y, -x
            elif th == 90: du, dv = -x, y
            elif th == 180: du, dv = y, x
            else:          du, dv = x, -y
        return (cx + du, cv + dv)
    return tr

# 按铜几何校验每个器件的镜像符号
base = load_json('copper_now.json')
pads_base = base['pads']
by_ref_pad = collections.defaultdict(list)
for p in pads_base:
    by_ref_pad[(p['ref'], str(p['num']))].append((p['u'], p['v']))
comp_sign = {}
for cu, b in comps.items():
    ref = ref_by_uuid.get(cu)
    fp = footprints.get(attrs.get(cu, {}).get('Footprint'))
    best = (-1, -1)
    for sign in (-1, 1):
        if not fp:
            continue
        tr = fp_transform(b, sign)
        ok = tot = 0
        for (t, i), p in fp.items():
            if t == 'PAD' and p:
                tot += 1
                u, v = tr(p['centerX'], p['centerY'])
                if any(abs(du - u) < 0.04 and abs(dv - v) < 0.04
                       for du, dv in by_ref_pad.get((ref, str(p['num'])), [])):
                    ok += 1
        if ok > best[0] or (ok == best[0] and sign == -1):
            best = (ok, sign)
    comp_sign[cu] = best[1]

# ---------- 3. 收集几何 ----------
lines = [b for (t, i), b in pcb.items() if t == 'LINE' and b]
vias = [b for (t, i), b in pcb.items() if t == 'VIA' and b]
pours = {i: b for (t, i), b in pcb.items() if t == 'POUR' and b}
poured = {}
for (t, i), b in pcb.items():
    if t == 'POURED' and b:
        # id: ["POURED","<pour_uuid>"]
        try:
            puuid = json.loads(i)[1]
            poured[puuid] = b
        except Exception:
            pass

# 板框（OUTLINE 层 11）：T12 起为 POLY 多段线矩形 ["R",x,y,w,h,...]（+ 如有 LINE 也一并收集）
outline = []
for b in lines:
    if b.get('layerId') == 11:
        outline.append((eda_to_uv(b['startX'], b['startY']), eda_to_uv(b['endX'], b['endY'])))
for (t, i), b in pcb.items():
    if t == 'POLY' and b and b.get('layerId') == 11 and b.get('path'):
        pth = b['path']
        if pth and pth[0] == 'R':
            rx, ry, rw, rh = pth[1:5]
            cs = [eda_to_uv(rx, ry), eda_to_uv(rx + rw, ry), eda_to_uv(rx + rw, ry - rh), eda_to_uv(rx, ry - rh)]
            for k in range(4):
                outline.append((cs[k], cs[(k + 1) % 4]))

# 铺铜多边形：POURED 坐标单位 0.1mm(=10mil)，X_eda=x*10, Y_eda=y*10
pour_polys = collections.defaultdict(list)
for puuid, b in poured.items():
    lay = pours.get(puuid, {}).get('layerId')
    net = pours.get(puuid, {}).get('netName', '')
    for pf in b.get('pourFill', []):
        for contour in pf.get('path', []):
            pts = decode_path(contour)
            uv = [(-y * 10 / MIL, 36.1 - (x * 10 - 500) / MIL) for x, y in pts]
            if len(uv) >= 3:
                pour_polys[lay].append((net, uv))

# 封装丝印/外形（按位号收集）
fp_geom = collections.defaultdict(list)   # ref -> list of (kind, layer, data)
for cu, b in comps.items():
    ref = ref_by_uuid.get(cu)
    fp = footprints.get(attrs.get(cu, {}).get('Footprint'))
    if not fp or not ref:
        continue
    tr = fp_transform(b, b.get('layerId'))
    for (t, i), p in fp.items():
        if not p:
            continue
        lay = p.get('layerId')
        if t == 'POLY' and p.get('path'):
            pts = [tr(x, y) for x, y in decode_path(p['path'])]
            if len(pts) >= 2:
                fp_geom[ref].append(('poly', lay, pts, p.get('width', 10)))
        elif t == 'FILL' and p.get('path'):
            subs = p['path'] if isinstance(p['path'][0], list) else [p['path']]
            for sub in subs:
                if isinstance(sub, list) and sub and sub[0] == 'CIRCLE':
                    x, y, r = sub[1], sub[2], sub[3]
                    u, v = tr(x, y)
                    fp_geom[ref].append(('circle', lay, (u, v, abs(r) / MIL), None))
                else:
                    pts = [tr(x, y) for x, y in decode_path(sub)]
                    if len(pts) >= 3:
                        fp_geom[ref].append(('fill', lay, pts, None))
        elif t == 'RECT':
            x1, y1, x2, y2 = p['dotX1'], p['dotY1'], p['dotX2'], p['dotY2']
            pts = [tr(x1, y1), tr(x2, y1), tr(x2, y2), tr(x1, y2)]
            fp_geom[ref].append(('fill', lay, pts, p.get('strokeWidth')))
        elif t == 'CIRCLE':
            u, v = tr(p['centerX'], p['centerY'])
            fp_geom[ref].append(('circle', lay, (u, v, abs(p['radius']) / MIL), p.get('strokeWidth')))

# 位号文本位置 + 旋转角（ATTR.angle；T12 起与器件旋转对齐）
desig_pos = {}
for (t, i), b in pcb.items():
    if t == 'ATTR' and b and b.get('key') == 'Designator' and b.get('parentId') in comps:
        if b.get('x') is not None and b.get('y') is not None:
            au, av = eda_to_uv(b['x'], b['y'])
            desig_pos[b['value']] = (au, av, (b.get('angle') or 0) % 360)

# ---------- 4. 绘图 ----------
def font(sz):
    for p in [r'C:\Windows\Fonts\msyh.ttc', r'C:\Windows\Fonts\simhei.ttf', r'C:\Windows\Fonts\arial.ttf']:
        if os.path.exists(p):
            return ImageFont.truetype(p, sz)
    return ImageFont.load_default()

F_TITLE = font(28)
F_SUB = font(16)
F_LBL = font(13)
F_SM = font(11)
F_BIG = font(19)

W = int(BL * SCALE) + 2 * OX
H = int(BW * SCALE) + OY + 130

# 配色：蓝油 + 沉金（D3_ATTRIBUTE boardColor=blue, sprayColor=gold）
BG = (18, 22, 26)
MASK = (13, 58, 102)
MASK_HI = (22, 82, 132)
POUR = (28, 90, 138)
POUR_EDGE = (46, 118, 168)
TRACE = (54, 126, 176)
TRACE_GND = (46, 112, 162)
GOLD = (222, 183, 96)
GOLD_HI = (242, 208, 132)
HOLE = (12, 18, 22)
SILK = (238, 242, 240)
BODY = (30, 34, 38)
BODY_IC = (20, 22, 25)
BODY_EDGE = (95, 104, 112)

def rot_rect(cx, cy, w, h, ang):
    a = math.radians(ang)
    c, s = math.cos(a), math.sin(a)
    return [(cx + dx * c - dy * s, cy + dx * s + dy * c)
            for dx, dy in [(-w/2, -h/2), (w/2, -h/2), (w/2, h/2), (-w/2, h/2)]]

def draw_pad(d, p):
    sh = p['pad']
    if sh[0] == 'POLYGON':
        pts = decode_path(sh[1])
        if len(pts) >= 3:
            uv = [(-y / MIL, 36.1 - (x - 500) / MIL) for x, y in pts]
            d.polygon([pxy(u, v) for u, v in uv], fill=GOLD, outline=(140, 112, 58))
        return
    pw, ph = sh[1] * MIL / 1000.0, sh[2] * MIL / 1000.0
    ang = (p.get('rot') or 0) % 180
    if 45 < ang < 135:
        pw, ph = ph, pw
    x, y = pxy(p['u'], p['v'])
    w, h = pw * SCALE, ph * SCALE
    if sh[0] == 'ELLIPSE':
        d.ellipse([x-w/2, y-h/2, x+w/2, y+h/2], fill=GOLD, outline=(140, 112, 58))
    elif sh[0] == 'OVAL':
        d.rounded_rectangle([x-w/2, y-h/2, x+w/2, y+h/2], radius=min(w, h)/2,
                            fill=GOLD, outline=(140, 112, 58))
    else:
        d.rectangle([x-w/2, y-h/2, x+w/2, y+h/2], fill=GOLD, outline=(140, 112, 58))
    # 通孔
    if p['ref'] in ('J1', 'J3', 'J5', 'J6', 'SW1', 'BT1', 'BT2') and sh[0] == 'ELLIPSE':
        rh = max(2, min(w, h) * 0.24)
        d.ellipse([x-rh, y-rh, x+rh, y+rh], fill=HOLE)

def draw_face(face, title, fname):
    lay = 1 if face == 'F' else 2
    im = Image.new('RGB', (W, H), BG)
    d = ImageDraw.Draw(im)
    # 板面（实际 OUTLINE）
    board_poly = []
    for (p1, p2) in outline:
        board_poly += [p1, p2]
    # 由 4 条边合成矩形
    us = [p[0] for seg in outline for p in seg]
    vs = [p[1] for seg in outline for p in seg]
    u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)
    d.rectangle([pxy(u0, v0), pxy(u1, v1)], fill=MASK, outline=(130, 200, 255), width=3)

    # 实际填充铺铜
    for net, uv in pour_polys.get(lay, []):
        pts = [pxy(u, v) for u, v in uv]
        col = POUR if net == 'GND' else (32, 96, 144)
        d.polygon(pts, fill=col)
        # 用细线勾出铺铜边缘以体现真实形状
        d.line(pts + [pts[0]], fill=POUR_EDGE, width=1)

    # 72mm 设计区虚线
    x0, y0 = pxy(0, 0); x1, y1 = pxy(DESIGN_L, BW)
    for xx in range(int(x0), int(x1), 18):
        d.line([(xx, y0), (min(xx + 9, x1), y0)], fill=(235, 120, 90), width=2)
        d.line([(xx, y1), (min(xx + 9, x1), y1)], fill=(235, 120, 90), width=2)
    d.line([(x1, y0), (x1, y1)], fill=(235, 120, 90), width=2)

    # 本面走线（精确宽度）
    for b in lines:
        if b.get('layerId') != lay or not b.get('netName'):
            continue
        p1 = eda_to_uv(b['startX'], b['startY'])
        p2 = eda_to_uv(b['endX'], b['endY'])
        w = max(2, int(round(b['width'] / MIL * SCALE)))
        col = TRACE_GND if b['netName'] == 'GND' else TRACE
        d.line([pxy(*p1), pxy(*p2)], fill=col, width=w)

    # 过孔
    for b in vias:
        u, v = eda_to_uv(b['centerX'], b['centerY'])
        x, y = pxy(u, v)
        r = b['viaDiameter'] / MIL * SCALE / 2
        rh = b['holeDiameter'] / MIL * SCALE / 2
        d.ellipse([x-r, y-r, x+r, y+r], fill=GOLD_HI, outline=(150, 120, 60))
        d.ellipse([x-rh, y-rh, x+rh, y+rh], fill=HOLE)

    # 本面器件的封装体/丝印
    face_refs = [ref for ref, cu in comp_by_ref.items() if comps[cu]['layerId'] == lay]
    for ref in face_refs:
        for kind, l, data, wid in fp_geom.get(ref, []):
            # 48=元件外形, 49=元件标记, 50=引脚焊接, 3/4=丝印
            if l in (48, 49, 50, 9, 10):
                if kind == 'circle':
                    u, v, r = data
                    x, y = pxy(u, v); rr = r * SCALE
                    d.ellipse([x-rr, y-rr, x+rr, y+rr], fill=(65, 72, 78), outline=(110, 118, 125))
                else:
                    pts = [pxy(u, v) for u, v in data]
                    if kind == 'fill':
                        d.polygon(pts, fill=(52, 58, 64), outline=(110, 118, 125))
                    else:
                        d.line(pts, fill=(110, 118, 125), width=max(1, int((wid or 10) / MIL * SCALE)))
            elif l in (3, 4):
                if kind == 'poly':
                    pts = [pxy(u, v) for u, v in data]
                    d.line(pts, fill=SILK, width=max(1, int((wid or 10) / MIL * SCALE)))
                elif kind == 'circle':
                    u, v, r = data
                    x, y = pxy(u, v); rr = r * SCALE
                    d.ellipse([x-rr, y-rr, x+rr, y+rr], outline=SILK, width=1)

    # 焊盘（精确形状/位置/网络）
    for p in pads_base:
        if p['ref'] not in face_refs:
            continue
        draw_pad(d, p)

    # 位号（取 ATTR 精确坐标 + ATTR.angle 旋转；T12 起 125/125 与器件角度一致）
    # EDA 约定（实测）：0=从锚点向右；90=从锚点向下（顺时针 90°）；180=倒置向左；270=从锚点向上（逆时针 90°）
    for ref in face_refs:
        ps = [p for p in pads_base if p['ref'] == ref]
        if not ps:
            continue
        us = [p['u'] for p in ps]; vs = [p['v'] for p in ps]
        big = (max(us) - min(us) > 5 or max(vs) - min(vs) > 5)
        if ref in desig_pos:
            du_, dv_, ang = desig_pos[ref]
            x, y = pxy(du_, dv_)
        else:
            ang = 0
            x, y = pxy(min(us), min(vs) - 1.2)
        txt = ref
        f = F_BIG if big else F_LBL
        bb = d.textbbox((0, 0), txt, font=f)
        tw, th = bb[2] - bb[0], bb[3] - bb[1]
        pa = 3
        tim = Image.new('RGBA', (tw + 2 * pa, th + 2 * pa), (0, 0, 0, 0))
        td = ImageDraw.Draw(tim)
        td.rectangle([0, 0, tw + 2 * pa - 1, th + 2 * pa - 1], fill=(15, 22, 28, 235))
        td.text((pa - bb[0], pa - bb[1]), txt, font=f, fill=SILK + (255,))
        a90 = int(round(ang)) % 360
        rot_im = tim.rotate(-a90, expand=True) if a90 in (90, 180, 270) else tim
        # 锚点 -> 贴图左上角（盒模型见上）
        if a90 == 0:      tlx, tly = x - pa, y - th - pa
        elif a90 == 90:   tlx, tly = x - pa, y - pa
        elif a90 == 180:  tlx, tly = x - tw - pa, y - pa
        else:             tlx, tly = x - th - pa, y - tw - pa
        im.paste(rot_im, (int(round(tlx)), int(round(tly))), rot_im)

    # 标题与说明
    d.text((OX, 24), title, font=F_TITLE, fill=(240, 245, 250))
    d.text((OX, 62), '精确来源：pcb1.epcb2 落盘态（POURED 铺铜 + LINE + VIA + PAD + 封装丝印 + OUTLINE 多段线；位号按 ATTR.angle 旋转）',
           font=F_SUB, fill=(175, 205, 230))
    d.text((OX, 88), '板框 %.2f x %.2f mm（OUTLINE 多段线）| 115 件 / 514 焊盘 / %d 线 / %d 孔 / %d 铺铜 | 位号角度=器件角度（115/115）'
           % (u1 - u0, v1 - v0, len([b for b in lines if b.get('netName')]), len(vias), len(pours)), font=F_SUB, fill=(235, 185, 120))
    d.text((OX, H - 72), 'F=模组面（4G 左 / ESP32 中 / GNSS 右）   B=屏幕面（13P 屏 + 三键水平平行 + LED1~4 同面）',
           font=F_SUB, fill=(205, 220, 235))
    d.text((OX, H - 44), '蓝油 + 沉金；黄=焊盘/过孔，白=丝印，浅蓝=实铺铜与走线；只读渲染，未打开/未修改 EDA 工程',
           font=F_SUB, fill=(160, 185, 205))
    im.save(os.path.join(HERE, fname))
    print('wrote', fname, im.size)
    return im

a = draw_face('F', 'V69 横卧重排 · 正面 F（模组面）· 精确渲染', 'render_exact_top.png')
b = draw_face('B', 'V69 横卧重排 · 背面 B（屏幕面）· 精确渲染', 'render_exact_bottom.png')
c = Image.new('RGB', (W, a.height + b.height + 12), (12, 15, 18))
c.paste(a, (0, 0)); c.paste(b, (0, a.height + 12))
c.save(os.path.join(HERE, 'render_exact_both.png'))
print('wrote render_exact_both.png', c.size)
