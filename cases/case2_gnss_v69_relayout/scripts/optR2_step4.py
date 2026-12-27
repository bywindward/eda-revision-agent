# -*- coding: utf-8 -*-
"""R2-StepC：L2 已移到 (13.6,2.8)（U3 正下方）。
   1) 删：全部 SW_L1/SW_L2 旧线+孔；GNSS_TXD 旧 via(13.61,2.95) 及其 4 段线（ac6357/eefd2e/4e19e4/2f7952）
   2) GNSS_TXD 重连：fakeA(14.92,4.26,lay16)→R47.1；fakeB(11.59,0.94,lay15)→R47.1（via 禁入 L2 矩形：用 999 层假 seg 只堵 vmask）
   3) SW_L1: L2.1→U3.8→U3.9；SW_L2: L2.2→U3.7→U3.6；主干尽量加宽（32/24/16 逐级）
"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2e.json"))
def P(ref, num):
    p = R.PADS[(ref, str(num))]; return {"ref": ref, "num": str(num), "u": p["u"], "v": p["v"]}

dels = []; delv = []
for l in C["lines"]:
    if l["net"] in ("SW_L1", "SW_L2"): dels.append(l["id"])
for v in C["vias"]:
    if v["net"] in ("SW_L1", "SW_L2"): delv.append(v["id"])
# GNSS_TXD via + its 4 lines: match via by pos, lines by one endpoint == via pos (net GNSS_TXD)
# GNSS_TXD 不动：via(13.61,2.95) 在 L2 两焊盘之间（距 pad 0.375/0.395mm ≥0.1），内层/F 线与 B 面 L2 焊盘无同层冲突
print("dels", len(dels), "delv", len(delv))
C["lines"] = [l for l in C["lines"] if l["id"] not in set(dels)]
C["vias"] = [v for v in C["vias"] if v["id"] not in set(delv)]
R.rebuild()

R.comp_face["__GA__"] = 16; R.comp_face["__GB__"] = 15
fakeA = {"ref": "__GA__", "num": "a", "u": 14.92, "v": 4.26}
fakeB = {"ref": "__GB__", "num": "b", "u": 11.59, "v": 0.94}
print("GNSS_TXD comps:", [(len(c["pads"]), len(c.get("lines", []))) for c in R.net_components("GNSS_TXD")])
print("SW_L1 comps:", [( [p["ref"]+"."+str(p["num"]) for p in c["pads"]], len(c.get("lines", []))) for c in R.net_components("SW_L1")])
print("SW_L2 comps:", [( [p["ref"]+"."+str(p["num"]) for p in c["pads"]], len(c.get("lines", []))) for c in R.net_components("SW_L2")])

lines_out = []; vias_out = []; extra = []
def add_extra(net, lay, u1, v1, u2, v2, w): extra.append((lay, "seg", net, (u1, v1, u2, v2, w * R.MIL), "virt"))
def add_blk_via(u, v, r=0.30):
    for lay in R.LAYERS: extra.append((lay, "circ", "__BLK__", (u, v, r), "blk"))
def add_via_forbid_seg(u1, v1, u2, v2, ow=0.0):
    # layer 999: not in LIDX -> only marks vmask (within 0.10+VIA_R+ow)
    extra.append((999, "seg", "__BLK__", (u1, v1, u2, v2, ow), "vblk"))
# forbid vias inside L2 rectangle: strips every 0.45mm (u 11.85..15.5, v 0.95..4.85) -> covers within 0.4mm
uu = 11.85
while uu <= 15.5:
    add_via_forbid_seg(uu, 0.95, uu, 4.85, 0.55)   # ow=0.55 -> need 0.10+0.30+0.55=0.95?? too wide; we want ~0.4
    uu += 0.6
# (re-do properly: need = 0.10 + VIA_R(0.30) + ow/2; want 0.40 => ow=0.0)
extra[:] = [e for e in extra if not (e[0] == 999)]
uu = 11.90
while uu <= 15.5:
    add_via_forbid_seg(uu, 0.95, uu, 4.85, 0.0)    # need=0.40 -> strips spaced 0.6 cover everything between
    uu += 0.55
for v in C["vias"]: add_blk_via(v["u"], v["v"])

def route(net, pa, pb, w=10, prefer=None, via_cost=14, prefer_cost=1.5, tag=""):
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
ok.append(route("SW_L1", P("L2", "1"), P("U3", "8"), prefer=2, tag="SW_L1 L2.1->U3.8"))
ok.append(route("SW_L1", P("U3", "9"), P("U3", "8"), prefer=2, tag="SW_L1 U3.9->U3.8"))
ok.append(route("SW_L2", P("L2", "2"), P("U3", "7"), prefer=2, tag="SW_L2 L2.2->U3.7"))
ok.append(route("SW_L2", P("U3", "6"), P("U3", "7"), prefer=2, tag="SW_L2 U3.6->U3.7"))
print("routes ok:", ok); assert all(ok)

for i, ln in enumerate(lines_out): C["lines"].append(dict(ln, id="newL%03d" % i))
for i, vn in enumerate(vias_out): C["vias"].append(dict(vn, id="newV%03d" % i))
R.rebuild()

# widen SW trunk lines where possible
WOPT = [32, 28, 24, 20, 16, 12]
for ln in lines_out:
    if ln["net"] in ("SW_L1", "SW_L2") and ln["w"] == 10:
        for w in WOPT:
            g, blk = R.check_seg(ln["net"], ln["lay"], ln["u1"], ln["v1"], ln["u2"], ln["v2"], w, clear=0.1005)
            if g >= 0.1005:
                ln["w"] = w; break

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
print("SW widths:", [(l["net"], l["lay"], l["w"], (l["u1"], l["v1"], l["u2"], l["v2"])) for l in lines_out if l["net"] in ("SW_L1", "SW_L2")])
json.dump({"dels": dels, "delv": delv, "lines": lines_out, "vias": vias_out}, open(os.path.join(HERE, "optR2_edits_c.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("written optR2_edits_c.json lines", len(lines_out), "vias", len(vias_out))
