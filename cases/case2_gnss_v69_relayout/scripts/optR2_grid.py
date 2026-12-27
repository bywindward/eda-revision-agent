# -*- coding: utf-8 -*-
"""R2 快速栅格空位搜索：0.1mm 占用栅格 + 积分图；按层/区域/矩形/间距找空位"""
import json, math, sys
import numpy as np
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
MIL = 0.0254
RES = 0.1
NU = int(round(72.0 / RES)) + 1   # 721
NV = int(round(36.1 / RES)) + 1   # 362
U0 = 0.0; V0 = 0.0
THT = {"J6"}
HOLES = [(38.98,29.90,0.35),(33.02,29.90,0.35),(11.84,24.46,0.5),(20.15,33.46,0.4),(62.50,31.80,0.45),(65.50,31.80,0.45),(54.50,21.95,0.5),(54.50,29.95,0.5)]

COPPER = WS + r"\t12_copper_opt2.json"
def load():
    C = json.loads(json.loads(open(COPPER, encoding="utf-8").read())["value"])
    face = {x[0]: x[4] for x in C["comps"]}
    return C, face

def is_tht(p): return p["ref"] in THT or (p["ref"] == "J1" and str(p["num"]) in ("13", "14", "15", "16"))

def pad_rect(p):
    pd = p["pad"]
    if pd and isinstance(pd, list) and pd and pd[0] == "POLYGON":
        nums = []
        for poly in pd[1:]:
            if isinstance(poly, list): nums += [x for x in poly if isinstance(x, (int, float))]
        S = 39.3701
        us = [-y/S for y in nums[1::2]]; vs = [36.1-(x-500)/S for x in nums[0::2]]
        return (min(us), min(vs), max(us), max(vs))
    rot = float(p.get("rot") or 0) % 180
    if not pd or len(pd) < 3 or not isinstance(pd[1], (int, float)): return (p["u"]-0.1, p["v"]-0.1, p["u"]+0.1, p["v"]+0.1)
    a, b = pd[1]*MIL, pd[2]*MIL
    eu, ev = (a, b) if abs(rot-90) < 1 else (b, a)
    return (p["u"]-eu/2, p["v"]-ev/2, p["u"]+eu/2, p["v"]+ev/2)

def pt_seg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    if L2==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2)); return math.hypot(px-(x1+t*dx),py-(y1+t*dy))

def mark_rect(mask, u0, v0, u1, v1):
    i0=max(0,int(math.floor((u0-U0)/RES))); i1=min(NU-1,int(math.ceil((u1-U0)/RES)))
    j0=max(0,int(math.floor((v0-V0)/RES))); j1=min(NV-1,int(math.ceil((v1-V0)/RES)))
    if i1>=i0 and j1>=j0: mask[j0:j1+1, i0:i1+1] = True

def mark_circle(mask, cu, cv, r):
    i0=max(0,int(math.floor((cu-r-U0)/RES))); i1=min(NU-1,int(math.ceil((cu+r-U0)/RES)))
    j0=max(0,int(math.floor((cv-r-V0)/RES))); j1=min(NV-1,int(math.ceil((cv+r-V0)/RES)))
    us = U0 + np.arange(i0, i1+1)*RES; vs = V0 + np.arange(j0, j1+1)*RES
    du = us[None,:]-cu; dv = vs[:,None]-cv
    m = du*du+dv*dv <= r*r
    mask[j0:j1+1, i0:i1+1] |= m

def mark_seg(mask, x1,y1,x2,y2, hw):
    i0=max(0,int(math.floor((min(x1,x2)-hw-U0)/RES))); i1=min(NU-1,int(math.ceil((max(x1,x2)+hw-U0)/RES)))
    j0=max(0,int(math.floor((min(y1,y2)-hw-V0)/RES))); j1=min(NV-1,int(math.ceil((max(y1,y2)+hw-V0)/RES)))
    if i1<i0 or j1<j0: return
    us = U0 + np.arange(i0, i1+1)*RES; vs = V0 + np.arange(j0, j1+1)*RES
    UU = us[None,:]; VV = vs[:,None]
    ax = UU-x1; ay = VV-y1; bx = x2-x1; by = y2-y1
    L2 = bx*bx+by*by
    if L2 == 0: t = np.zeros_like(UU)
    else: t = np.clip((ax*bx+ay*by)/L2, 0, 1)
    d = np.hypot(UU-(x1+t*bx), VV-(y1+t*by))
    mask[j0:j1+1, i0:i1+1] |= (d <= hw)

def build_mask(layer, margin=0.15, skip_nets=(), extra_mask=None, block_comps=False, comp_pad=0.2):
    C, face = load()
    mask = np.zeros((NV, NU), dtype=bool)
    if block_comps:
        bbox = {}
        for p in C["pads"]:
            r = pad_rect(p)
            b = bbox.setdefault(p["ref"], [1e9, 1e9, -1e9, -1e9])
            b[0] = min(b[0], r[0]); b[1] = min(b[1], r[1]); b[2] = max(b[2], r[2]); b[3] = max(b[3], r[3])
        for ref, b in bbox.items():
            if face.get(ref, 1) != layer: continue
            mark_rect(mask, b[0]-comp_pad, b[1]-comp_pad, b[2]+comp_pad, b[3]+comp_pad)
    for p in C["pads"]:
        lays = [1,2,15,16,17,18] if is_tht(p) else [face.get(p["ref"],1)]
        if layer not in lays: continue
        if p["net"] in skip_nets: continue
        # 归并 U1.41 多子 pad 由 pad_rect 自动处理
        r = pad_rect(p)
        mark_rect(mask, r[0]-margin, r[1]-margin, r[2]+margin, r[3]+margin)
    for l in C["lines"]:
        if l["lay"] != layer: continue
        if l["net"] in skip_nets: continue
        mark_seg(mask, l["u1"], l["v1"], l["u2"], l["v2"], l["w"]*MIL/2 + margin)
    for v in C["vias"]:
        if v["net"] in skip_nets: continue
        mark_circle(mask, v["u"], v["v"], v["d"]*MIL/2 + margin)
    for (hu,hv,hr) in HOLES:
        mark_circle(mask, hu, hv, hr + margin)
    # 板边 margin
    edge = int(math.ceil(margin/RES))
    mask[:edge,:] = True; mask[-edge:,:] = True; mask[:,:edge] = True; mask[:,-edge:] = True
    return mask

def integral(mask):
    return np.pad(mask.astype(np.int32).cumsum(0).cumsum(1), ((1,0),(1,0)))

def rect_free(integ, cu, cv, hw, hh):
    i0=int(math.floor((cu-hw-U0)/RES)); i1=int(math.ceil((cu+hw-U0)/RES)); j0=int(math.floor((cv-hh-V0)/RES)); j1=int(math.ceil((cv+hh-V0)/RES))
    if i0<0 or j0<0 or i1>=NU or j1>=NV: return False
    s = integ[j1+1,i1+1]-integ[j0,i1+1]-integ[j1+1,i0]+integ[j0,i0]
    return s == 0

def find_spots(integ, u0,u1,v0,v1, hw,hh, step=0.25):
    out=[]; cu=u0
    while cu<=u1+1e-9:
        cv=v0
        while cv<=v1+1e-9:
            if rect_free(integ,cu,cv,hw,hh): out.append((round(cu,2),round(cv,2)))
            cv+=step
        cu+=step
    return out

if __name__ == "__main__":
    # quick self-test: L2 near U3
    m = build_mask(2, 0.15, skip_nets=("SW_L1","SW_L2"))
    I = integral(m)
    sp = find_spots(I, 11.5, 16.5, 1.5, 3.3, 1.72, 2.05, 0.25)
    print("L2 near U3 (skip SW):", len(sp), sp[:20])
