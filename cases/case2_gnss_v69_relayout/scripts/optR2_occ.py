# -*- coding: utf-8 -*-
"""R2 占用分析工具：按层统计/找空位（读 t12_copper_opt2.json）"""
import json, math, sys
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = json.loads(json.loads(open(WS + r"\t12_copper_opt2.json", encoding="utf-8").read())["value"])
MIL = 0.0254
comps = {x[0]: x for x in C["comps"]}
face = {r: x[4] for r, x in comps.items()}
THT = {"J6"}
def is_tht(p): return p["ref"] in THT or (p["ref"] == "J1" and str(p["num"]) in ("13", "14", "15", "16"))
HOLES = [(38.98,29.90,0.35),(33.02,29.90,0.35),(11.84,24.46,0.5),(20.15,33.46,0.4),(62.50,31.80,0.45),(65.50,31.80,0.45),(54.50,21.95,0.5),(54.50,29.95,0.5)]

def pad_ext(p):
    pd = p["pad"]; rot = float(p.get("rot") or 0) % 180
    if not pd or len(pd) < 3 or not isinstance(pd[1], (int, float)):
        return (0.2, 0.2)
    a, b = pd[1]*MIL, pd[2]*MIL
    if abs(rot-90) < 1: return (a, b)
    return (b, a)

def pad_rect(p):
    """returns (u0,v0,u1,v1) for a pad (RECT or POLYGON)"""
    pd = p["pad"]
    if pd and isinstance(pd, list) and pd and pd[0] == "POLYGON":
        nums = []
        for poly in pd[1:]:
            if isinstance(poly, list):
                nums += [x for x in poly if isinstance(x, (int, float))]
        S = 39.3701
        us = [-y/S for y in nums[1::2]]; vs = [36.1-(x-500)/S for x in nums[0::2]]
        return (min(us), min(vs), max(us), max(vs))
    eu, ev = pad_ext(p)
    return (p["u"]-eu/2, p["v"]-ev/2, p["u"]+eu/2, p["v"]+ev/2)

def rect_dist(px, py, r):
    dx = max(r[0]-px, 0, px-r[2]); dy = max(r[1]-py, 0, py-r[3]); return math.hypot(dx, dy)
def pt_seg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L2=dx*dx+dy*dy
    if L2==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L2)); return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_seg(a,b):
    def ccw(A,B,C_): return (C_[1]-A[1])*(B[0]-A[0]) > (B[1]-A[1])*(C_[0]-A[0])
    def inter(A,B,C_,D):
        return ccw(A,C_,D)!=ccw(B,C_,D) and ccw(A,B,C_)!=ccw(A,B,D)
    if inter((a[0],a[1]),(a[2],a[3]),(b[0],b[1]),(b[2],b[3])): return 0.0
    return min(pt_seg(a[0],a[1],b[0],b[1],b[2],b[3]), pt_seg(a[2],a[3],b[0],b[1],b[2],b[3]),
               pt_seg(b[0],b[1],a[0],a[1],a[2],a[3]), pt_seg(b[2],b[3],a[0],a[1],a[2],a[3]))
def rect_seg(r, s):
    # segment vs axis-aligned rect distance
    x1,y1,x2,y2 = s
    inside = lambda x,y: r[0]-1e-9<=x<=r[2]+1e-9 and r[1]-1e-9<=y<=r[3]+1e-9
    if inside(x1,y1) or inside(x2,y2): return 0.0
    # sample-free exact: check against 4 rect edges
    edges=[(r[0],r[1],r[2],r[1]),(r[2],r[1],r[2],r[3]),(r[2],r[3],r[0],r[3]),(r[0],r[3],r[0],r[1])]
    return min(seg_seg((x1,y1,x2,y2),e) for e in edges)

def block_dist(layer, u, v):
    """min clearance from point (u,v) to anything on this layer"""
    best = 1e9; who = None
    for p in C["pads"]:
        lays = [1,2,15,16,17,18] if is_tht(p) else [face.get(p["ref"],1)]
        if layer not in lays: continue
        r = pad_rect(p)
        d = rect_dist(u, v, r)
        if d < best: best = d; who = ("P", p["ref"], p["num"], p["net"])
    for l in C["lines"]:
        if l["lay"] != layer: continue
        d = pt_seg(u, v, l["u1"], l["v1"], l["u2"], l["v2"]) - l["w"]*MIL/2
        if d < best: best = d; who = ("L", l["net"], l["id"][-6:])
    for vv in C["vias"]:
        d = math.hypot(u-vv["u"], v-vv["v"]) - vv["d"]*MIL/2
        if d < best: best = d; who = ("V", vv["net"], vv["id"][-6:])
    for (hu,hv,hr) in HOLES:
        d = math.hypot(u-hu, v-hv) - hr
        if d < best: best = d; who = ("H", round(hu,2), round(hv,2))
    return best, who

def region_min(layer, u0, u1, v0, v1, step=0.25):
    """min clearance & where in rect region"""
    bu, bv = None, None; bd = 1e9
    u = u0
    while u <= u1 + 1e-9:
        v = v0
        while v <= v1 + 1e-9:
            d, w = block_dist(layer, u, v)
            if d < bd: bd, bu, bv, bw = d, u, v, w
            v += step
        u += step
    return bd, bu, bv, bw

def list_items(layer, u0, u1, v0, v1):
    items = []
    for p in C["pads"]:
        lays = [1,2,15,16,17,18] if is_tht(p) else [face.get(p["ref"],1)]
        if layer in lays and u0-1 <= p["u"] <= u1+1 and v0-1 <= p["v"] <= v1+1:
            items.append(("PAD", p["ref"]+"."+str(p["num"]), p["net"], round(p["u"],2), round(p["v"],2), p["pad"][1:3]))
    for l in C["lines"]:
        if l["lay"] == layer and u0 <= max(l["u1"],l["u2"]) and min(l["u1"],l["u2"]) <= u1 and v0 <= max(l["v1"],l["v2"]) and min(l["v1"],l["v2"]) <= v1:
            items.append(("LINE", l["net"], l["id"][-6:], round(l["u1"],2), round(l["v1"],2), round(l["u2"],2), round(l["v2"],2), l["w"]))
    return items

if __name__ == "__main__":
    # U3 / L2 pads & SW nets
    print("== U3 pads ==")
    for p in C["pads"]:
        if p["ref"] == "U3": print("  U3.%-2s %-9s (%.2f,%.2f) %s" % (p["num"], p["net"], p["u"], p["v"], p["pad"][1:3]))
    print("== L2 pads ==")
    for p in C["pads"]:
        if p["ref"] == "L2": print("  L2.%-2s %-9s (%.2f,%.2f) %s rot=%s" % (p["num"], p["net"], p["u"], p["v"], p["pad"][1:3], p.get("rot")))
    print("== U8 pads 41-44 ==")
    for p in C["pads"]:
        if p["ref"] == "U8" and str(p["num"]) in ("41","42","43","44"): print("  U8.%s %-8s (%.2f,%.2f) %s" % (p["num"], p["net"], p["u"], p["v"], p["pad"][1:3]))
    print("== U12 pads ==")
    for p in C["pads"]:
        if p["ref"] == "U12": print("  U12.%-2s %-9s (%.2f,%.2f) %s rot=%s" % (p["num"], p["net"], p["u"], p["v"], p["pad"][1:3], p.get("rot")))
    print("== U13 pads ==")
    for p in C["pads"]:
        if p["ref"] == "U13": print("  U13.%-2s %-9s (%.2f,%.2f) %s rot=%s" % (p["num"], p["net"], p["u"], p["v"], p["pad"][1:3], p.get("rot")))
