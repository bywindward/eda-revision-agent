# -*- coding: utf-8 -*-
"""R2-Step7（修 E 的 6 条 NC）：
   - 删 3 个 3V3 孤儿铜岛：U12.8 那次坏扇出的 9 条线 + 旧 U13.4 链 3 条 + 旧 C38 链 7 条
   - J5.4 (TF VDD) 补回 3V3 过孔 (64.37,25.85)
   - U12.8 重做扇出：escape 短桩 (6.75,26.86)->(6.6,27.7) + A* 到 layer18 假目标 (6.6,28.6)
"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2j.json"))

DEL = [  # (lay, u1,v1,u2,v2, tag)
 (1, 6.60,27.70,6.65,27.50,"u12.8bad"),(1, 6.65,27.50,6.40,27.50,""),(1, 6.40,27.50,6.40,27.25,""),(1, 6.40,27.25,6.15,27.25,""),
 (1, 6.15,27.25,6.15,26.00,""),(1, 6.15,26.00,6.40,26.00,""),(1, 6.40,26.00,6.40,25.75,""),(1, 6.40,25.75,6.75,25.86,""),
 (2, 6.75,26.86,6.60,27.70,"u12.8stub"),
 (2, 65.11,28.75,64.81,29.05,"oldu13a"),(2, 64.81,29.05,64.81,29.46,""),(2, 64.81,29.46,65.10,29.75,""),
 (2, 65.90,29.00,65.90,28.75,"oldc38a"),(2, 67.40,29.00,65.90,29.00,""),(2, 67.40,28.00,67.40,29.00,""),
 (2, 67.15,28.00,67.40,28.00,""),(2, 67.15,26.00,67.15,28.00,""),(2, 67.38,26.00,67.15,26.00,""),(2, 67.40,26.00,67.38,26.00,""),
]
def match(net, lay, a, b, c, d):
    for l in C["lines"]:
        if l["net"] != net or l["lay"] != lay: continue
        if (abs(l["u1"]-a)<0.02 and abs(l["v1"]-b)<0.02 and abs(l["u2"]-c)<0.02 and abs(l["v2"]-d)<0.02) or (abs(l["u1"]-c)<0.02 and abs(l["v1"]-d)<0.02 and abs(l["u2"]-a)<0.02 and abs(l["v2"]-b)<0.02):
            return l
    return None
dels = []; miss = []
for (lay,a,b,c,d,tag) in DEL:
    l = match("3V3", lay, a, b, c, d)
    if l: dels.append(l["id"])
    else: miss.append((lay,a,b,c,d))
dels = sorted(set(dels))
print("dels", len(dels), "miss", miss)
assert not miss
C["lines"] = [l for l in C["lines"] if l["id"] not in set(dels)]
R.rebuild()

lines_out = []; vias_out = []
# J5.4 via
g, blk = R.check_via("3V3", 64.37, 25.85, clear=0.1001)
print("J5.4 via gap", round(g,3), blk[:2] if blk else "")
assert g >= 0.1001
vias_out.append({"net":"3V3","u":64.37,"v":25.85,"d":23.622,"h":11.811})

# U12.8 fanout
extra = []
for v in C["vias"]:
    for lay in R.LAYERS: extra.append((lay, "circ", "__BLK__", (v["u"], v["v"], 0.30), "blk"))
# escape stub check
g1,_ = R.check_seg("3V3", 2, 6.75, 26.86, 6.60, 27.70, 10, clear=0.1005)
print("U12.8 escape stub gap", round(g1,3))
assert g1 >= 0.1005
R.comp_face["__S__"] = 2; R.comp_face["__P18__"] = 18
fs = {"ref":"__S__","num":"x","u":6.60,"v":27.70}
done=False
for (tx,ty) in [(6.6,28.6),(5.9,28.2),(7.3,28.4),(6.6,28.2),(5.8,27.9),(7.4,27.6),(4.9,27.9)]:
    R.comp_face["__S__"] = 2; R.comp_face["__P18__"] = 18
    pb = {"ref":"__P18__","num":"x","u":tx,"v":ty}
    res = R.connect("3V3", fs, pb, prefer_layer=2, via_cost=14, prefer_cost=1.5, extra=extra, w_mil=10)
    if not res: continue
    nz=[s for s in res["segs"] if abs(s[1]-s[3])>0.01 or abs(s[2]-s[4])>0.01]
    lset=sorted(set(s[0] for s in res["segs"]))
    print("try target",(tx,ty),"=> segs_nz",len(nz),"vias",len(res["vias"]),"layers",lset)
    if len(nz)>0 and (18 in lset) and any((v[0]==2 and v[2]==18) or (v[0]==18 and v[2]==2) or v[2]==18 or v[0]==18 for v in res["vias"]):
        # accept: stub + route
        lines_out.append({"net":"3V3","lay":2,"u1":6.75,"v1":26.86,"u2":6.60,"v2":27.70,"w":10})
        for (lay,u1,v1,u2,v2) in res["segs"]:
            if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
            lines_out.append({"net":"3V3","lay":lay,"u1":round(u1,2),"v1":round(v1,2),"u2":round(u2,2),"v2":round(v2,2),"w":10})
        for (l1,vv,l2) in res["vias"]:
            vias_out.append({"net":"3V3","u":round(vv[0],2),"v":round(vv[1],2),"d":23.622,"h":11.811})
        done=True; break
print("U12.8 fanout done:", done)
assert done
for ln in lines_out: C["lines"].append(dict(ln, id="fL%03d" % len(C["lines"])))
for vn in vias_out: C["vias"].append(dict(vn, id="fV%03d" % len(C["vias"])))
R.rebuild()
bad=[]
for ln in lines_out:
    g, blk = R.check_seg(ln["net"], ln["lay"], ln["u1"], ln["v1"], ln["u2"], ln["v2"], ln["w"], clear=0.1001)
    if g < 0.0999: bad.append(("L", ln, round(g,3), str(blk)[:60]))
for vn in vias_out:
    g, blk = R.check_via("3V3", vn["u"], vn["v"], clear=0.1001)
    if g < 0.0999: bad.append(("V", vn, round(g,3), str(blk)[:60]))
hh=[]
for vn in vias_out:
    md = min([math.hypot(vn["u"]-v["u"], vn["v"]-v["v"]) for v in C["vias"] if not (abs(v["u"]-vn["u"])<1e-6 and abs(v["v"]-vn["v"])<1e-6)] + [9])
    print("  via (%.2f,%.2f) min dist to other vias %.2f" % (vn["u"], vn["v"], md))
    if md < 0.62: hh.append((vn, md))
print("bad:", len(bad), bad[:4], "hole-hole:", hh)
json.dump({"dels":dels,"delv":[],"lines":lines_out,"vias":vias_out}, open(os.path.join(HERE,"optR2_edits_e2.json"),"w",encoding="utf-8"), ensure_ascii=False)
print("written optR2_edits_e2.json lines",len(lines_out),"vias",len(vias_out))
