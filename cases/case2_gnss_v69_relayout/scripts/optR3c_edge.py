# -*- coding: utf-8 -*-
"""R3c-1 模拟：屏边5件微调 C30+Q3+R27+R28+R32"""
import sys, os, json, math, copy
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
S = 39.3701
BASE = R.init(os.path.join(WS, "t12_copper_R3f.json"))
C = copy.deepcopy(BASE)
DEL_L = ["b23cf5", "5c3bf5", "930084", "052f9d", "1d4668", "313ddf", "ff4624", "ae2122", "18618e", "b22e0b", "2547f9"]
dels = [l["id"] for l in C["lines"] if l["id"][-6:] in DEL_L]
print("matched dels", len(dels), "(expect 11)")
assert len(dels) == 11
C["lines"] = [l for l in C["lines"] if l["id"] not in dels]
pass
moves = {"C30": (49.30, 11.60), "Q3": (39.60, 18.55), "R27": (42.00, 18.35), "R28": (44.10, 18.35), "R32": (46.20, 18.35)}
# 重新算所有 pad（按各自原相对偏移保持）：直接用新中心 + 原 pad-center 相对偏移
oldc = {"C30": (48.90, 11.60), "Q3": (39.60, 18.00), "R27": (42.00, 17.80), "R28": (44.10, 17.80), "R32": (46.20, 17.80)}
for p in C["pads"]:
    if p["ref"] in moves:
        ou, ov = oldc[p["ref"]]; nu, nv = moves[p["ref"]]
        p["u"] = round(p["u"] - ou + nu, 2); p["v"] = round(p["v"] - ov + nv, 2)
newL = [
 {"net": "VUSB", "lay": 2, "u1": 50.47, "v1": 10.82, "u2": 49.30, "v2": 10.82, "w": 32},
 {"net": "GND", "lay": 2, "u1": 49.30, "v1": 12.37, "u2": 48.10, "v2": 12.37, "w": 10},
 {"net": "GND", "lay": 2, "u1": 49.30, "v1": 12.37, "u2": 49.99, "v2": 13.46, "w": 10},
 {"net": "LCD_BL_EN", "lay": 2, "u1": 38.64, "v1": 19.50, "u2": 38.64, "v2": 19.10, "w": 10},
 {"net": "LCD_BL_EN", "lay": 2, "u1": 38.64, "v1": 19.10, "u2": 38.64, "v2": 18.34, "w": 10},
 {"net": "LCD_BL_EN", "lay": 2, "u1": 38.64, "v1": 19.10, "u2": 47.05, "v2": 19.10, "w": 10},
 {"net": "LCD_BL_EN", "lay": 2, "u1": 47.05, "v1": 19.10, "u2": 46.71, "v2": 18.35, "w": 10},
 {"net": "LCD_BK", "lay": 2, "u1": 42.51, "v1": 16.88, "u2": 42.51, "v2": 18.35, "w": 10},
 {"net": "LCD_CS", "lay": 2, "u1": 43.59, "v1": 15.49, "u2": 43.59, "v2": 18.35, "w": 10},
 {"net": "GND", "lay": 2, "u1": 38.30, "v1": 16.71, "u2": 38.64, "v2": 17.60, "w": 10},
 {"net": "GND", "lay": 2, "u1": 45.69, "v1": 17.16, "u2": 45.69, "v2": 18.35, "w": 10},
]
newV = []
for i, l in enumerate(newL): C["lines"].append(dict(l, id="r3d%03d" % i))
for i, v in enumerate(newV): C["vias"].append(dict(v, id="r3dv%03d" % i))
R.init.__globals__["C"] = C
R.rebuild()
bad = []
for l in newL:
    g, b = R.check_seg(l["net"], l["lay"], l["u1"], l["v1"], l["u2"], l["v2"], l["w"], 0.1001)
    tag = "" if g >= 0.0999 else " <<< " + str(b[:2])
    if g < 0.0999: bad.append(("L", l, round(g, 3), str(b[:2])[:90]))
    print(" L %-10s w%-2d (%.2f,%.2f)-(%.2f,%.2f) gap=%.3f%s" % (l["net"], l["w"], l["u1"], l["v1"], l["u2"], l["v2"], g, tag))
for v in newV:
    g, b = R.check_via(v["net"], v["u"], v["v"], clear=0.1001)
    dv = min(math.hypot(v["u"] - o["u"], v["v"] - o["v"]) for o in C["vias"] if o["id"] != "r3dv000")
    print(" V %-5s (%.2f,%.2f) gap=%.3f viaDist=%.2f" % (v["net"], v["u"], v["v"], g, dv))
    if g < 0.0999 or dv < 0.78: bad.append(("V", v, round(g, 3), round(dv, 2)))
for ref in moves:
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
        for h in R.HOLES if hasattr(R, "HOLES") else []: pass
print("BAD:", bad[:10], "count", len(bad))
if not bad:
    ed = {"dels": dels, "delv": [], "lines": newL, "vias": newV,
          "moves": [[r, round(500 + (36.1 - moves[r][1]) * S, 3), round(-moves[r][0] * S, 3), rot] for r, rot in (("C30", 180), ("Q3", 90), ("R27", 90), ("R28", 90), ("R32", 90))]}
    # delv 需完整 id
    full_v = [v["id"] for v in BASE["vias"] if v["id"][-6:] == "22d272"]
    ed["delv"] = full_v
    json.dump(ed, open(os.path.join(HERE, "optR3c_edits_1.json"), "w", encoding="utf-8"))
    print("written optR3c_edits_1.json; delv", full_v)
