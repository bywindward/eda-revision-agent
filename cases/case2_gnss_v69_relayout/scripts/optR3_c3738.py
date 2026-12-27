# -*- coding: utf-8 -*-
import sys, os, json, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2_final_recheck.json"))
def num(p): return str(p["num"])
def move_ref(ref, du, dv):
    for p in C["pads"]:
        if p["ref"] == ref: p["u"] = round(p["u"] + du, 2); p["v"] = round(p["v"] + dv, 2)
old = ["6cd306e9d5300430", "f16a2cf160912b11"]
C["lines"] = [l for l in C["lines"] if l["id"] not in old]
move_ref("C37", -0.45, 0.0); move_ref("C38", 0.55, 0.55)
p37 = [p for p in C["pads"] if p["ref"] == "C37"]; p38 = [p for p in C["pads"] if p["ref"] == "C38"]
print("new C37 pads:", [(num(p), p["net"], p["u"], p["v"]) for p in p37])
print("new C38 pads:", [(num(p), p["net"], p["u"], p["v"]) for p in p38])
u1310 = [p for p in C["pads"] if p["ref"] == "U13" and num(p) == "10"][0]
c37_1 = [p for p in p37 if num(p) == "1"][0]; c38_1 = [p for p in p38 if num(p) == "1"][0]
new = [{"net": "IMU_CAP", "lay": 2, "u1": u1310["u"], "v1": u1310["v"], "u2": c37_1["u"], "v2": c37_1["v"], "w": 10},
       {"net": "3V3", "lay": 2, "u1": c38_1["u"], "v1": c38_1["v"], "u2": 63.15, "v2": 16.25, "w": 10}]
for i, l in enumerate(new): C["lines"].append(dict(l, id="r3b%d" % i))
R.rebuild()
for l in new:
    g, b = R.check_seg(l["net"], l["lay"], l["u1"], l["v1"], l["u2"], l["v2"], l["w"], 0.1001)
    print("line", l["net"], "(%.2f,%.2f)-(%.2f,%.2f) gap %.3f" % (l["u1"], l["v1"], l["u2"], l["v2"], g), "" if g >= 0.0999 else str(b)[:4])
for ref in ("C37", "C38"):
    for p in C["pads"]:
        if p["ref"] != ref: continue
        r = R.rect_of(p); bad = []
        for l in C["lines"]:
            if l["lay"] != 2 or l["net"] == p["net"]: continue
            g = R.seg_rect(l["u1"], l["v1"], l["u2"], l["v2"], r) - l["w"] * R.MIL / 2
            if g < 0.1: bad.append(("L", l["net"], round(g, 3)))
        for v in C["vias"]:
            if v["net"] == p["net"]: continue
            g = R.pt_rect(v["u"], v["v"], r) - v["d"] / 2 * R.MIL
            if g < 0.1: bad.append(("V", v["net"], round(g, 3)))
        for q in C["pads"]:
            if q["ref"] == ref or q["net"] == p["net"] or q["net"] is None: continue
            fq = R.comp_face.get(q["ref"], 1)
            if fq != 2 and not R.is_tht(q): continue
            rq = R.rect_of(q); dx = max(r[0] - rq[2], rq[0] - r[2], 0); dy = max(r[1] - rq[3], rq[1] - r[3], 0); g = math.hypot(dx, dy)
            if g < 0.1: bad.append(("P", q["ref"] + "." + num(q), round(g, 3)))
        print(ref, num(p), "bad:", bad[:5])
json.dump({"dels": old, "delv": [], "lines": new, "vias": []}, open(os.path.join(HERE, "optR3_edits_c3738.json"), "w", encoding="utf-8"))
print("written")
