# -*- coding: utf-8 -*-
"""R3b-2 尝试：屏顶条带腾位后迁 C9/C10/C11/C25。
   1) 删旧 3V3 簇铜(23 线/4 孔) (含 C10 GND 桩、C25 两段)
   2) LED2_A 水平段下移 v 3.75→4.15 (腾出扇出孔带)
   3) C9/C10/C11/C25 → 顶条带 v=2.62, rot270
   4) 各 3V3 焊盘下引 0.93mm 到 via(v=3.55) 落 3V3 平面
"""
import sys, os, json, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R3d.json"))
S = 39.3701
DEL_L = ["58004a","05c55d","f12040","e11298","c36a27","5bc694","b73f23","5c8fdf","f05a55","01e09a","2b6ab0",
         "07120b","6f2946","90b21e","04e647","824fa5","ea6d08","4e97c8","5f3067","f408a0",
         "1e3c66","8eb6f2","b45409",
         "704614","9c3e39","97609c"]   # last 3 = LED2_A 旧三小段
DEL_V = ["c587c8","5db2b6","73ba93","190f30"]
dels = [l["id"] for l in C["lines"] if l["id"][-6:] in DEL_L]
delv = [v["id"] for v in C["vias"] if v["id"][-6:] in DEL_V]
print("dels", len(dels), "(expect 26) delv", len(delv), "(expect 4)")
assert len(dels) == 26 and len(delv) == 4
C["lines"] = [l for l in C["lines"] if l["id"] not in dels]
C["vias"] = [v for v in C["vias"] if v["id"] not in delv]
new_lines = [
    {"net": "LED2_A", "lay": 2, "u1": 26.15, "v1": 5.0, "u2": 26.15, "v2": 4.15, "w": 10},
    {"net": "LED2_A", "lay": 2, "u1": 26.15, "v1": 4.15, "u2": 37.80, "v2": 4.15, "w": 10},
    {"net": "LED2_A", "lay": 2, "u1": 37.80, "v1": 4.15, "u2": 37.80, "v2": 3.70, "w": 10},
    {"net": "LED2_A", "lay": 2, "u1": 37.80, "v1": 3.70, "u2": 38.40, "v2": 3.70, "w": 10},
    {"net": "LED2_A", "lay": 2, "u1": 38.40, "v1": 3.70, "u2": 38.65, "v2": 3.95, "w": 10},
    {"net": "LED2_A", "lay": 2, "u1": 38.65, "v1": 3.95, "u2": 38.65, "v2": 4.0, "w": 10},
]
MOVE = {"C9": (27.35, 2.62), "C10": (30.15, 2.62), "C11": (32.95, 2.62), "C25": (35.75, 2.62)}
new_vias = []
VIA_V = 3.55
fan = {}
for ref, (cu, cv) in MOVE.items():
    # 3V3 pad is left pad = center - 0.775 in u (rot270)
    pu = round(cu - 0.775, 2)
    fan[ref] = pu
    new_lines.append({"net": "3V3", "lay": 2, "u1": pu, "v1": cv, "u2": pu, "v2": VIA_V, "w": 10})
    new_vias.append({"net": "3V3", "u": pu, "v": VIA_V, "d": 23.622, "h": 11.811})
print("fanout 3V3 pads:", fan)
# rebuild model
for i, l in enumerate(new_lines): C["lines"].append(dict(l, id="r3c%03d" % i))
for i, v in enumerate(new_vias): C["vias"].append(dict(v, id="r3cv%03d" % i))
for p in C["pads"]:
    if p["ref"] in MOVE:
        cu, cv = MOVE[p["ref"]]; du = round(cu - 0.0, 2)
        pass
# adjust pad coords of moved caps: compute from old positions (rot180: pad1 at v-0.77, pad2 at v+0.78; after rot270 pad1 left, pad2 right)
for ref, (cu, cv) in MOVE.items():
    ps = [p for p in C["pads"] if p["ref"] == ref]
    for p in ps:
        if str(p["num"]) == "1": p["u"] = round(cu - 0.775, 2); p["v"] = cv
        else: p["u"] = round(cu + 0.775, 2); p["v"] = cv
R.rebuild()
bad = []
for l in new_lines:
    g, b = R.check_seg(l["net"], l["lay"], l["u1"], l["v1"], l["u2"], l["v2"], l["w"], 0.1001)
    print(" L %-6s (%.2f,%.2f)-(%.2f,%.2f) gap=%.3f %s" % (l["net"], l["u1"], l["v1"], l["u2"], l["v2"], g, "" if g >= 0.0999 else str(b)[:3]))
    if g < 0.0999: bad.append(l)
for v in new_vias:
    g, b = R.check_via(v["net"], v["u"], v["v"], clear=0.1001)
    dist = min(math.hypot(v["u"] - o["u"], v["v"] - o["v"]) for o in C["vias"] if o["id"] != "r3cv%03d" % new_vias.index(v))
    print(" V %-6s (%.2f,%.2f) gap=%.3f minViadist=%.2f %s" % (v["net"], v["u"], v["v"], g, dist, "" if g >= 0.0999 else str(b)[:3]))
    if g < 0.0999 or dist < 0.78: bad.append(v)
# moved pads vs other copper layer2
for ref in MOVE:
    for p in C["pads"]:
        if p["ref"] != ref: continue
        rr = R.rect_of(p)
        for l in C["lines"]:
            if l["lay"] != 2 or l["net"] == p["net"]: continue
            g = R.seg_rect(l["u1"], l["v1"], l["u2"], l["v2"], rr) - l["w"] * R.MIL / 2
            if g < 0.1: bad.append(("padL", ref, p["num"], l["net"], round(g, 3)))
        for v in C["vias"]:
            if v["net"] == p["net"]: continue
            g = R.pt_rect(v["u"], v["v"], rr) - v["d"] / 2 * R.MIL
            if g < 0.1: bad.append(("padV", ref, p["num"], v["net"], round(g, 3)))
        for q in C["pads"]:
            if q["ref"] == ref or q["net"] == p["net"] or q["net"] is None: continue
            if R.comp_face.get(q["ref"], 1) != 2 and not R.is_tht(q): continue
            rq = R.rect_of(q); dx = max(rr[0] - rq[2], rq[0] - rr[2], 0); dy = max(rr[1] - rq[3], rq[1] - rr[3], 0); g = math.hypot(dx, dy)
            if g < 0.1: bad.append(("padP", ref, p["num"], "%s.%s" % (q["ref"], q["num"]), round(g, 3)))
print("BAD:", bad[:8], "count", len(bad))
# write edits (dels+delv+lines+vias) & moves
ed = {"dels": dels, "delv": delv, "lines": new_lines, "vias": new_vias,
      "moves": [[r, round(500 + (36.1 - MOVE[r][1]) * S, 3), round(-MOVE[r][0] * S, 3), 270] for r in MOVE]}
json.dump(ed, open(os.path.join(HERE, "optR3b_edits_3.json"), "w", encoding="utf-8"))
print("written edits_3")
