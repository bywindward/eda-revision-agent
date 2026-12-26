# -*- coding: utf-8 -*-
"""电源走线原位加宽：对 VSYS/BAT+/3V3/VUSB/VBUS 的 10mil 段，逐段尝试加宽（保持端点/层不变），
   通过 check_seg(OBS) + 定位孔 clearance 的最大宽度才采用；输出 t12_edits_opt1.json"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_final.json"))
NETS = ["VSYS", "BAT+", "3V3", "VUSB", "VBUS"]
dels = []; lines_out = []
stat = {}
for t in C["lines"]:
    if t["net"] not in NETS or t["w"] != 10: continue
    best = 10
    for w in (32, 28, 24, 20, 16, 12):
        g, blk = R.check_seg(t["net"], t["lay"], t["u1"], t["v1"], t["u2"], t["v2"], w, clear=0.1005)
        if g < 0.1005: continue
        # holes
        ok = True
        for (hu, hv, hr) in R.HOLE_RHO:
            if R.pt_seg(hu, hv, t["u1"], t["v1"], t["u2"], t["v2"]) < hr + w * R.MIL / 2 + 0.1005:
                ok = False; break
        # board edge
        hw = w * R.MIL / 2
        if ok and (min(t["u1"], t["u2"]) - hw < 0.1 or max(t["u1"], t["u2"]) + hw > 71.9 or min(t["v1"], t["v2"]) - hw < 0.1 or max(t["v1"], t["v2"]) + hw > 36.0): ok = False
        if ok: best = w; break
    stat.setdefault(t["net"], {"n": 0, "w": {}})
    stat[t["net"]]["n"] += 1
    stat[t["net"]]["w"][best] = stat[t["net"]]["w"].get(best, 0) + 1
    if best > 10:
        dels.append(t["id"])
        lines_out.append({"net": t["net"], "lay": t["lay"], "u1": t["u1"], "v1": t["v1"], "u2": t["u2"], "v2": t["v2"], "w": best})
print("stat:", json.dumps(stat, ensure_ascii=False))
print("widen:", len(lines_out), "of", sum(v["n"] for v in stat.values()), "dels", len(dels))
json.dump({"dels": dels, "delv": [], "lines": lines_out, "vias": []}, open(os.path.join(HERE, "t12_edits_opt1.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("written t12_edits_opt1.json")
