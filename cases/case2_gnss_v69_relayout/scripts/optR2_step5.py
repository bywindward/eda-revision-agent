# -*- coding: utf-8 -*-
"""R2-StepD：修 SW_L1：删 2 条与 U3.15 EP 多边形(box 13.21..14.79, 4.80..9.20) 冲突的 w32 线，
   重路由 L2.1->U3.8（把 EP bbox 作为 __BLK__ rect 加进障碍），再按 EP bbox 校验加宽。"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2f.json"))
EP = (13.21, 4.80, 14.79, 9.20)   # U3.15 EP polygon bbox in uv
def P(ref, num):
    p = R.PADS[(ref, str(num))]; return {"ref": ref, "num": str(num), "u": p["u"], "v": p["v"]}

DEL = [("SW_L1", 2, 14.79, 2.8, 14.9, 5.5), ("SW_L1", 2, 14.9, 5.5, 15.45, 5.5)]
dels = []
for (net, lay, a, b, c, d) in DEL:
    hit = [l["id"] for l in C["lines"] if l["net"] == net and l["lay"] == lay and
           ((abs(l["u1"]-a) < 0.02 and abs(l["v1"]-b) < 0.02 and abs(l["u2"]-c) < 0.02 and abs(l["v2"]-d) < 0.02) or
            (abs(l["u1"]-c) < 0.02 and abs(l["v1"]-d) < 0.02 and abs(l["u2"]-a) < 0.02 and abs(l["v2"]-b) < 0.02))]
    print("del", (net, a, b, c, d), "->", [h[-6:] for h in hit]); dels += hit
assert len(dels) == 2
C["lines"] = [l for l in C["lines"] if l["id"] not in set(dels)]
R.rebuild()
print("SW_L1 comps now:", [([p["ref"]+"."+str(p["num"]) for p in c["pads"]], len(c.get("lines", []))) for c in R.net_components("SW_L1")])

lines_out = []; vias_out = []
extra = [(2, "rect", "__BLK__", EP, "ep")]
for v in C["vias"]:
    for lay in R.LAYERS: extra.append((lay, "circ", "__BLK__", (v["u"], v["v"], 0.30), "blk"))
def add_extra(net, lay, u1, v1, u2, v2, w): extra.append((lay, "seg", net, (u1, v1, u2, v2, w * R.MIL), "virt"))
def add_extra_via(net, u, v):
    for lay in R.LAYERS: extra.append((lay, "circ", net, (u, v, 23.622 * R.MIL / 2), "virt"))
res = R.connect("SW_L1", P("L2", "1"), P("U3", "8"), prefer_layer=2, via_cost=14, prefer_cost=1.5, extra=extra, w_mil=10)
assert res, "NO PATH"
segs = []
for (lay, u1, v1, u2, v2) in res["segs"]:
    if abs(u1-u2) < 0.01 and abs(v1-v2) < 0.01: continue
    segs.append([lay, round(u1, 2), round(v1, 2), round(u2, 2), round(v2, 2), 10])
print("route segs:", segs, "vias:", res["vias"])

# widen in place w/ EP check
def ep_gap(x1, y1, x2, y2, halfw):
    # distance from segment to EP bbox
    def pt_rect(px, py):
        dx = max(EP[0]-px, 0, px-EP[2]); dy = max(EP[1]-py, 0, py-EP[3]); return math.hypot(dx, dy)
    def seg_seg(a, b):
        def ccw(A, B, C_): return (C_[1]-A[1])*(B[0]-A[0]) > (B[1]-A[1])*(C_[0]-A[0])
        def inter(A, B, C_, D): return ccw(A, C_, D) != ccw(B, C_, D) and ccw(A, B, C_) != ccw(A, B, D)
        if inter((a[0], a[1]), (a[2], a[3]), (b[0], b[1]), (b[2], b[3])): return 0.0
        p = lambda px, py, x1, y1, x2, y2: (lambda dx, dy, L2: math.hypot(px-x1, py-y1) if L2 == 0 else math.hypot(px-(x1+max(0, min(1, ((px-x1)*dx+(py-y1)*dy)/L2))*dx), py-(y1+max(0, min(1, ((px-x1)*dx+(py-y1)*dy)/L2))*dy)))(x2-x1, y2-y1, (x2-x1)**2+(y2-y1)**2)
        return min(p(a[0], a[1], *b), p(a[2], a[3], *b), p(b[0], b[1], *a), p(b[2], b[3], *a))
    def inside(x, y): return EP[0] <= x <= EP[2] and EP[1] <= y <= EP[3]
    if inside(x1, y1) or inside(x2, y2): return 0.0 - halfw
    edges = [(EP[0], EP[1], EP[2], EP[1]), (EP[2], EP[1], EP[2], EP[3]), (EP[2], EP[3], EP[0], EP[3]), (EP[0], EP[3], EP[0], EP[1])]
    d = min(seg_seg((x1, y1, x2, y2), e) for e in edges)
    return d - halfw

for s in segs:
    lay, u1, v1, u2, v2, w0 = s
    best = 10
    for w in (32, 28, 24, 20, 16, 12):
        g, blk = R.check_seg("SW_L1", lay, u1, v1, u2, v2, w, clear=0.1005, extra=[(lay, "rect", "__BLK__", EP, "ep")])
        if g < 0.1005: continue
        if ep_gap(u1, v1, u2, v2, w * R.MIL / 2) < 0.1005: continue
        best = w; break
    s[5] = best
    ln = {"net": "SW_L1", "lay": lay, "u1": u1, "v1": v1, "u2": u2, "v2": v2, "w": best}
    lines_out.append(ln); add_extra("SW_L1", lay, u1, v1, u2, v2, best)
print("final SW_L1 segs:", [(l["u1"], l["v1"], l["u2"], l["v2"], l["w"]) for l in lines_out])

# validate
for i, ln in enumerate(lines_out): C["lines"].append(dict(ln, id="newL%03d" % i))
R.rebuild()
bad = []
for ln in lines_out:
    g, blk = R.check_seg(ln["net"], ln["lay"], ln["u1"], ln["v1"], ln["u2"], ln["v2"], ln["w"], clear=0.1001)
    eg = ep_gap(ln["u1"], ln["v1"], ln["u2"], ln["v2"], ln["w"] * R.MIL / 2)
    if g < 0.0999 or eg < 0.0999: bad.append((ln, round(g, 3), round(eg, 3)))
print("bad:", bad)
json.dump({"dels": dels, "delv": [], "lines": lines_out, "vias": []}, open(os.path.join(HERE, "optR2_edits_d.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("written optR2_edits_d.json")
