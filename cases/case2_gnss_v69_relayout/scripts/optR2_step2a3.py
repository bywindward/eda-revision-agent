# -*- coding: utf-8 -*-
"""R2-StepA3：重做（回滚后）C23/C10/C9/C11 移到 U1 pin2 旁的接线
   顺序：先 GND 短桩+过孔（C10.2、C23.2），再把所有既有 via 作为 __BLK__ 圈(避 via 相杀)，
   再 A* 3V3：C23.1->U1.2, C10.1->U1.2, C11.1->C9.1, C9.1->C10.1；最后全量 gap 复核。
"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2a.json"))
def P(ref, num):
    p = R.PADS[(ref, str(num))]; return {"ref": ref, "num": str(num), "u": p["u"], "v": p["v"]}

# 1) remove old stubs
OLD = [("3V3", 1, 43.90, 3.13), ("GND", 1, 43.90, 4.68), ("3V3", 2, 38.30, 5.22), ("GND", 2, 38.30, 6.78),
       ("3V3", 2, 38.30, 7.92), ("GND", 2, 38.30, 9.48), ("3V3", 2, 38.30, 10.62), ("GND", 2, 38.30, 12.18)]
dels = []
for (net, lay, u, v) in OLD:
    hit = [l["id"] for l in C["lines"] if l["net"] == net and l["lay"] == lay and min(math.hypot(l["u1"]-u, l["v1"]-v), math.hypot(l["u2"]-u, l["v2"]-v)) < 0.12]
    if len(hit) == 0: print("WARN no stub for", net, lay, u, v)
    dels += hit
print("dels", len(dels))
C["lines"] = [l for l in C["lines"] if l["id"] not in set(dels)]
R.rebuild()

lines_out = []; vias_out = []; extra = []
def add_extra(net, lay, u1, v1, u2, v2, w):
    extra.append((lay, "seg", net, (u1, v1, u2, v2, w * R.MIL), "virt"))
def add_blk_via(u, v, r=0.30):
    for lay in R.LAYERS: extra.append((lay, "circ", "__BLK__", (u, v, r), "blk"))

# 2) GND stubs
def gnd_stub(ref, num, vu, vv, lay):
    p = P(ref, num)
    g1, b1 = R.check_seg("GND", lay, p["u"], p["v"], vu, vv, 10, clear=0.1001)
    g2, b2 = R.check_via("GND", vu, vv, clear=0.1001)
    md = min([math.hypot(vu - x["u"], vv - x["v"]) for x in C["vias"]] + [9])
    ok = g1 >= 0.12 and g2 >= 0.12 and md >= 0.65
    print("  GND stub %s.%s -> (%.2f,%.2f): gap seg %.3f via %.3f mind %.2f ok=%s" % (ref, num, vu, vv, g1, g2, md, ok))
    assert ok, (ref, num, g1, g2, md)
    ln = {"net": "GND", "lay": lay, "u1": round(p["u"], 2), "v1": round(p["v"], 2), "u2": round(vu, 2), "v2": round(vv, 2), "w": 10}
    vn = {"net": "GND", "u": round(vu, 2), "v": round(vv, 2), "d": 23.622, "h": 11.811}
    lines_out.append(ln); vias_out.append(vn)
    add_extra("GND", lay, ln["u1"], ln["v1"], ln["u2"], ln["v2"], 10)
    for lay2 in R.LAYERS: extra.append((lay2, "circ", "GND", (vu, vv, 23.622 * R.MIL / 2), "virt"))
    add_blk_via(vu, vv)
gnd_stub("C10", "2", 23.0, 6.6, 2)
gnd_stub("C23", "2", 22.8, 5.4, 1)

# 3) block all existing vias for via placement (same-net hole-hole!)
for v in C["vias"]: add_blk_via(v["u"], v["v"])

def route(net, pa, pb, w=10, prefer=1, via_cost=14, prefer_cost=1.5, tag=""):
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
ok.append(route("3V3", P("C23", "1"), P("U1", "2"), prefer=1, tag="C23.1->U1.2"))
ok.append(route("3V3", P("C10", "1"), P("U1", "2"), prefer=2, tag="C10.1->U1.2"))
ok.append(route("3V3", P("C11", "1"), P("C9", "1"), prefer=2, tag="C11.1->C9.1"))
ok.append(route("3V3", P("C9", "1"), P("C10", "1"), prefer=2, via_cost=18, tag="C9.1->C10.1"))
print("routes ok:", ok)
assert all(ok)

# 4) combined gap check: add new items into C & rebuild
for i, ln in enumerate(lines_out): C["lines"].append(dict(ln, id="newL%03d" % i))
for i, vn in enumerate(vias_out): C["vias"].append(dict(vn, id="newV%03d" % i))
R.rebuild()
bad = []
for ln in lines_out:
    g, blk = R.check_seg(ln["net"], ln["lay"], ln["u1"], ln["v1"], ln["u2"], ln["v2"], ln["w"], clear=0.1001)
    if g < 0.0999: bad.append(("L", ln, round(g, 3), str(blk)[:60]))
for vn in vias_out:
    g, blk = R.check_via(vn["net"], vn["u"], vn["v"], clear=0.1001)
    if g < 0.0999: bad.append(("V", vn, round(g, 3), str(blk)[:60]))
# hole-hole among all vias
hh = []
allv = [(v["u"], v["v"], v["net"]) for v in C["vias"]]
for i in range(len(allv)):
    for j in range(i+1, len(allv)):
        d = math.hypot(allv[i][0]-allv[j][0], allv[i][1]-allv[j][1])
        if d < 0.60 and ("new" in str(allv[i]) or True):
            # only report if involves a new via
            pass
newv = [(v["u"], v["v"]) for v in vias_out]
for (u, v) in newv:
    for (x, y, net) in allv:
        if abs(u-x) < 1e-6 and abs(v-y) < 1e-6: continue
        d = math.hypot(u-x, v-y)
        if d < 0.62: hh.append(((u, v), (round(x, 2), round(y, 2), net), round(d, 2)))
print("bad gaps:", len(bad), bad[:6])
print("hole-hole<0.62 pairs:", hh[:8])
json.dump({"dels": dels, "delv": [], "lines": lines_out, "vias": vias_out}, open(os.path.join(HERE, "optR2_edits_a.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("written optR2_edits_a.json lines", len(lines_out), "vias", len(vias_out))
