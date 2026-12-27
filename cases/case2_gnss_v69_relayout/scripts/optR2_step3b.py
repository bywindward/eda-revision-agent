# -*- coding: utf-8 -*-
"""R2-StepB：C19/C20/C21 搬到 U8.42/43 旁后的接线
   1) 删旧位 9 条桩线，并清理旧区 (49.5..57.5,15..20.5) 的孤儿线/孔（VSYS/GND）
   2) A*: C19.1->U8.42, C20.1->U8.43, C21.1->C20.1（via 避让：既有 via 全部 __BLK__ 圈）
"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2c.json"))
def P(ref, num):
    p = R.PADS[(ref, str(num))]; return {"ref": ref, "num": str(num), "u": p["u"], "v": p["v"]}

DEL = [("GND", 2, 50.40, 17.77, 50.40, 19.79), ("GND", 2, 50.67, 17.50, 50.40, 17.77), ("VSYS", 2, 50.52, 16.11, 50.40, 16.22),
       ("GND", 2, 55.00, 17.77, 52.70, 17.77), ("GND", 2, 52.19, 17.77, 52.70, 17.77), ("VSYS", 2, 55.00, 16.22, 52.70, 16.22),
       ("VSYS", 2, 52.70, 16.22, 52.58, 16.11), ("GND", 2, 55.00, 17.77, 56.32, 19.09), ("VSYS", 2, 55.79, 16.22, 55.00, 16.22)]
dels = []; miss = []
for (net, lay, a, b, c, d) in DEL:
    hit = [l["id"] for l in C["lines"] if l["net"] == net and l["lay"] == lay and
           ((abs(l["u1"]-a) < 0.02 and abs(l["v1"]-b) < 0.02 and abs(l["u2"]-c) < 0.02 and abs(l["v2"]-d) < 0.02) or
            (abs(l["u1"]-c) < 0.02 and abs(l["v1"]-d) < 0.02 and abs(l["u2"]-a) < 0.02 and abs(l["v2"]-b) < 0.02))]
    if len(hit) != 1: miss.append((net, lay, a, b, c, d, len(hit)))
    dels += hit
delv = []
print("dels", len(dels), "miss", miss)
assert not miss
C["lines"] = [l for l in C["lines"] if l["id"] not in set(dels)]
R.rebuild()

# orphan prune in old box
def in_box(u, v): return 49.5 <= u <= 57.5 and 15.0 <= v <= 20.5
for it in range(6):
    rm_l = []; rm_v = []
    # pad points in box
    padpts = [(p["u"], p["v"], p["ref"]+"."+str(p["num"])) for p in C["pads"] if in_box(p["u"], p["v"])]
    # remaining lines in box (VSYS/GND)
    bl = [l for l in C["lines"] if in_box(l["u1"], l["v1"]) and in_box(l["u2"], l["v2"]) and l["net"] in ("VSYS", "GND")]
    bv = [v for v in C["vias"] if in_box(v["u"], v["v"]) and v["net"] in ("VSYS", "GND")]
    # node points: endpoints of box lines & box vias & pads
    def deg_line(l):
        pts = [(l["u1"], l["v1"]), (l["u2"], l["v2"])]; deg = 0
        for (x, y) in pts:
            n = 0
            for l2 in C["lines"]:
                if l2["id"] == l["id"]: continue
                if min(math.hypot(l2["u1"]-x, l2["v1"]-y), math.hypot(l2["u2"]-x, l2["v2"]-y)) < 0.08: n += 1
            for v in C["vias"]:
                if math.hypot(v["u"]-x, v["v"]-y) < 0.25: n += 1
            for (px, py, nm) in padpts:
                if math.hypot(px-x, py-y) < 0.8: n += 1
            if n == 0: deg = 1  # dead end found
        return deg
    for l in bl:
        if deg_line(l): rm_l.append(l["id"])
    for v in bv:
        n = 0
        for l2 in C["lines"]:
            if min(math.hypot(l2["u1"]-v["u"], l2["v1"]-v["v"]), math.hypot(l2["u2"]-v["u"], l2["v2"]-v["v"])) < 0.12: n += 1
        for (px, py, nm) in padpts:
            if math.hypot(px-v["u"], py-v["v"]) < 0.8: n += 1
        if n == 0: rm_v.append(v["id"])
    if not rm_l and not rm_v: break
    print("prune round", it, "lines", [(x[-6:]) for x in rm_l], "vias", [x[-6:] for x in rm_v])
    dels += rm_l; delv += rm_v
    C["lines"] = [l for l in C["lines"] if l["id"] not in set(rm_l)]
    C["vias"] = [v for v in C["vias"] if v["id"] not in set(rm_v)]
    R.rebuild()

lines_out = []; vias_out = []; extra = []
def add_extra(net, lay, u1, v1, u2, v2, w): extra.append((lay, "seg", net, (u1, v1, u2, v2, w * R.MIL), "virt"))
def add_blk_via(u, v, r=0.30):
    for lay in R.LAYERS: extra.append((lay, "circ", "__BLK__", (u, v, r), "blk"))
for v in C["vias"]: add_blk_via(v["u"], v["v"])
def route(net, pa, pb, w=10, prefer=2, via_cost=14, prefer_cost=1.5, tag=""):
    res = R.connect(net, pa, pb, prefer_layer=prefer, via_cost=via_cost, prefer_cost=prefer_cost, extra=extra, w_mil=w)
    if not res: print("  NO PATH", tag); return False
    ns = 0; nv = 0
    for (lay, u1, v1, u2, v2) in res["segs"]:
        if abs(u1-u2) < 0.01 and abs(v1-v2) < 0.01: continue
        ln = {"net": net, "lay": lay, "u1": round(u1, 2), "v1": round(v1, 2), "u2": round(u2, 2), "v2": round(v2, 2), "w": w}
        lines_out.append(ln); add_extra(net, lay, ln["u1"], ln["v1"], ln["u2"], ln["v2"], w); ns += 1
    for (l1, vv, l2) in res["vias"]:
        vias_out.append({"net": net, "u": round(vv[0], 2), "v": round(vv[1], 2), "d": 23.622, "h": 11.811})
        for lay2 in R.LAYERS: extra.append((lay2, "circ", net, (vv[0], vv[1], 23.622 * R.MIL / 2), "virt"))
        add_blk_via(vv[0], vv[1]); nv += 1
    print("  A* %s: segs=%d vias=%d layers=%s" % (tag, ns, nv, sorted(set(s[0] for s in res["segs"]))))
    return True
ok = []
ok.append(route("VSYS", P("C20", "1"), P("U8", "43"), prefer=2, tag="C20.1->U8.43"))
ok.append(route("VSYS", P("C19", "1"), P("U8", "42"), prefer=2, tag="C19.1->U8.42"))
ok.append(route("VSYS", P("C21", "1"), P("C20", "1"), prefer=2, tag="C21.1->C20.1"))
print("routes ok:", ok)
assert all(ok)
# combined check
for i, ln in enumerate(lines_out): C["lines"].append(dict(ln, id="newL%03d" % i))
for i, vn in enumerate(vias_out): C["vias"].append(dict(vn, id="newV%03d" % i))
R.rebuild()
bad = []
for ln in lines_out:
    g, blk = R.check_seg(ln["net"], ln["lay"], ln["u1"], ln["v1"], ln["u2"], ln["v2"], ln["w"], clear=0.1001)
    if g < 0.0999: bad.append(("L", ln, round(g, 3), str(blk)[:70]))
for vn in vias_out:
    g, blk = R.check_via(vn["net"], vn["u"], vn["v"], clear=0.1001)
    if g < 0.0999: bad.append(("V", vn, round(g, 3), str(blk)[:70]))
allv = [(v["u"], v["v"], v["net"]) for v in C["vias"]]
hh = []
for vn in vias_out:
    for (x, y, net) in allv:
        if abs(vn["u"]-x) < 1e-6 and abs(vn["v"]-y) < 1e-6: continue
        d = math.hypot(vn["u"]-x, vn["v"]-y)
        if d < 0.62: hh.append(((vn["u"], vn["v"]), (round(x, 2), round(y, 2), net), round(d, 2)))
print("bad gaps:", len(bad), bad[:6]); print("hole-hole:", hh[:8])
json.dump({"dels": dels, "delv": delv, "lines": lines_out, "vias": vias_out}, open(os.path.join(HERE, "optR2_edits_b.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("written optR2_edits_b.json lines", len(lines_out), "vias", len(vias_out))
