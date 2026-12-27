# -*- coding: utf-8 -*-
"""R2-StepE：U12/U13 + C35-C38 已搬到新位置（R2h 态）。
   1) 删旧铜：IMU_SCL/SDA/CAP 全部线+孔；旧焊盘处的 3V3/GND 桩线；旧区孤儿线/孔
   2) 重连：IMU_CAP(U13.10->C37.1)；(SCL/SDA) 生成树连通 U1/R5x/U12/U13；3V3 各焊盘扇出过孔到 3V3 平面(layer18)
"""
import json, sys, os, math
HERE = r"C:\Users\Administrator\WorkBuddy\PCB\GNSS_Board\_lab\eda"
sys.path.insert(0, HERE)
import t12_router as R
WS = r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work"
C = R.init(os.path.join(WS, "t12_copper_R2i.json"))
def P(ref, num):
    p = R.PADS[(ref, str(num))]; return {"ref": ref, "num": str(num), "u": p["u"], "v": p["v"]}

OLD = [("GND",56.25,27.84),("GND",56.75,27.84),("GND",57.25,27.84),("GND",57.91,29.0),("GND",57.91,29.5),("GND",62.73,28.75),("GND",62.73,29.75),
       ("3V3",57.91,28.5),("3V3",57.75,30.16),("3V3",56.09,29.5),("3V3",63.25,27.73),("3V3",65.28,29.75),("3V3",65.28,28.75),
       ("GND",59.42,29.0),("GND",59.42,30.4),("GND",59.13,27.6),("GND",66.42,27.8),("3V3",60.38,29.0),("3V3",60.38,30.4),("3V3",67.38,27.8)]
dels=set(); delv=set()
for l in C["lines"]:
    if l["net"] in ("IMU_SCL","IMU_SDA","IMU_CAP"): dels.add(l["id"])
for v in C["vias"]:
    if v["net"] in ("IMU_SCL","IMU_SDA","IMU_CAP"): delv.add(v["id"])
for net,u,v in OLD:
    for l in C["lines"]:
        if l["net"]==net and min(math.hypot(l["u1"]-u,l["v1"]-v),math.hypot(l["u2"]-u,l["v2"]-v))<0.12: dels.add(l["id"])
C["lines"]=[l for l in C["lines"] if l["id"] not in dels]
C["vias"]=[v for v in C["vias"] if v["id"] not in delv]
R.rebuild()

# orphan prune in old box for 3V3/GND
def in_box(u,v): return 54.5<=u<=68.5 and 25.8<=v<=32.0
for it in range(8):
    padpts=[(p["u"],p["v"]) for p in C["pads"] if in_box(p["u"],p["v"])]
    bl=[l for l in C["lines"] if in_box(l["u1"],l["v1"]) and in_box(l["u2"],l["v2"]) and l["net"] in ("3V3","GND")]
    bv=[v for v in C["vias"] if in_box(v["u"],v["v"]) and v["net"] in ("3V3","GND")]
    rm_l=[]; rm_v=[]
    def neighbors(x,y,skip_id):
        n=0
        for l2 in C["lines"]:
            if l2["id"]==skip_id: continue
            if min(math.hypot(l2["u1"]-x,l2["v1"]-y),math.hypot(l2["u2"]-x,l2["v2"]-y))<0.1: n+=1
        for vv in C["vias"]:
            if math.hypot(vv["u"]-x,vv["v"]-y)<0.25: n+=1
        return n
    for l in bl:
        n1=neighbors(l["u1"],l["v1"],l["id"]); n2=neighbors(l["u2"],l["v2"],l["id"])
        p1=any(math.hypot(px-l["u1"],py-l["v1"])<0.8 for px,py in padpts); p2=any(math.hypot(px-l["u2"],py-l["v2"])<0.8 for px,py in padpts)
        if (n1==0 and not p1) or (n2==0 and not p2): rm_l.append(l["id"])
    for v in bv:
        n=0
        for l2 in C["lines"]:
            if min(math.hypot(l2["u1"]-v["u"],l2["v1"]-v["v"]),math.hypot(l2["u2"]-v["u"],l2["v2"]-v["v"]))<0.1: n+=1
        if n==0 and not any(math.hypot(px-v["u"],py-v["v"])<0.85 for px,py in padpts): rm_v.append(v["id"])
    if not rm_l and not rm_v: break
    print("prune",it,"lines",[x[-6:] for x in rm_l],"vias",[x[-6:] for x in rm_v])
    dels.update(rm_l); delv.update(rm_v)
    C["lines"]=[l for l in C["lines"] if l["id"] not in rm_l]
    C["vias"]=[v for v in C["vias"] if v["id"] not in rm_v]
    R.rebuild()
print("dels",len(dels),"delv",len(delv))

lines_out=[]; vias_out=[]; extra=[]
def add_extra(net,lay,u1,v1,u2,v2,w): extra.append((lay,"seg",net,(u1,v1,u2,v2,w*R.MIL),"virt"))
def add_blk_via(u,v,r=0.30):
    for lay in R.LAYERS: extra.append((lay,"circ","__BLK__",(u,v,r),"blk"))
for v in C["vias"]: add_blk_via(v["u"],v["v"])
seq=[0]
def commit(res, net, w=10, tag=""):
    ns=0; nv=0
    for (lay,u1,v1,u2,v2) in res["segs"]:
        if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
        seq[0]+=1
        ln={"net":net,"lay":lay,"u1":round(u1,2),"v1":round(v1,2),"u2":round(u2,2),"v2":round(v2,2),"w":w}
        lines_out.append(ln); C["lines"].append(dict(ln,id="nL%03d"%seq[0])); add_extra(net,lay,ln["u1"],ln["v1"],ln["u2"],ln["v2"],w); ns+=1
    for (l1,vv,l2) in res["vias"]:
        vn={"net":net,"u":round(vv[0],2),"v":round(vv[1],2),"d":23.622,"h":11.811}
        vias_out.append(vn); C["vias"].append(dict(vn,id="nV%03d"%seq[0])); 
        for lay2 in R.LAYERS: extra.append((lay2,"circ",net,(vv[0],vv[1],23.622*R.MIL/2),"virt"))
        add_blk_via(vv[0],vv[1]); nv+=1
    R.rebuild()
    print("  %s: segs=%d vias=%d layers=%s"%(tag,ns,nv,sorted(set(s[0] for s in res["segs"]))))
    return (ns+nv)>0

def try_route(net, pa, pb, prefs=(None,2,17,16,15,18), vcosts=(14,22), tag=""):
    for pf in prefs:
        for vc in vcosts:
            res=R.connect(net,pa,pb,prefer_layer=pf,via_cost=vc,prefer_cost=1.5,extra=extra,w_mil=10)
            if res and commit(res,net,tag=tag+(" pf=%s vc=%s"%(pf,vc))): return True
    print("  NO PATH",tag); return False

def connect_net_tree(net, tag):
    for rd in range(8):
        comps=R.net_components(net)
        if len(comps)<=1: print("  %s connected (%d comps left)"%(tag,len(comps))); return True
        best=None
        for i in range(len(comps)):
            for j in range(i+1,len(comps)):
                for pa in comps[i]["pads"]:
                    for pb in comps[j]["pads"]:
                        d=math.hypot(pa["u"]-pb["u"],pa["v"]-pb["v"])
                        if best is None or d<best[0]: best=(d,pa,pb)
        d,pa,pb=best
        print("  %s pair %s.%s <-> %s.%s d=%.1f"%(tag,pa["ref"],pa["num"],pb["ref"],pb["num"],d))
        if not try_route(net,pa,pb,tag="%s %s.%s->%s.%s"%(tag,pa["ref"],pa["num"],pb["ref"],pb["num"])): return False
    return len(R.net_components(net))<=1

# --- IMU_CAP
cap_ok=try_route("IMU_CAP", P("U13","10"), P("C37","1"), prefs=(2,), vcosts=(14,), tag="IMU_CAP U13.10->C37.1")
# --- SCL / SDA trees
scl_ok=connect_net_tree("IMU_SCL","SCL")
sda_ok=connect_net_tree("IMU_SDA","SDA")
print("cap",cap_ok,"scl",scl_ok,"sda",sda_ok)

# --- 3V3 fanout: each moved 3V3 pad -> fake via on layer 18
R.comp_face["__P18__"]=18
off=[(0,1.0),(0,-1.0),(1.0,0),(-1.0,0),(0.8,0.8),(-0.8,0.8),(0.8,-0.8),(-0.8,-0.8),(0,1.4),(0,-1.4),(1.3,0),(-1.3,0),(0,1.9),(-1.6,0.9),(1.4,1.2),(-1.4,-1.2),(1.4,-1.2),(-1.4,1.2)]
pads3=["U12.5","U12.8","U12.12","U12.13?"]
fa=[]
for tagr in ["U12.5","U12.8","U12.12","C35.1","C36.1","U13.13","U13.2","U13.4","C38.1"]:
    r,n=tagr.split("."); pa=P(r,n); done=False
    for (du,dv) in off:
        pb={"ref":"__P18__","num":"x","u":pa["u"]+du,"v":pa["v"]+dv}
        res=R.connect("3V3",pa,pb,prefer_layer=2,via_cost=14,prefer_cost=1.5,extra=extra,w_mil=10)
        if res and commit(res,"3V3",tag="3V3 fanout %s ->(%.2f,%.2f)"%(tagr,pb["u"],pb["v"])):
            done=True; break
    if not done: print("  3V3 fanout FAIL",tagr); fa.append(tagr)
print("3V3 fanout fails:",fa)

# ================= FIX: grid-isolated pads =================
R.comp_face["__S__"] = 2; R.comp_face["__S1__"] = 1; R.comp_face["__S2__"] = 2
def add_line(net,lay,u1,v1,u2,v2,w=10,why=""):
    seq[0]+=1
    ln={"net":net,"lay":lay,"u1":round(u1,2),"v1":round(v1,2),"u2":round(u2,2),"v2":round(v2,2),"w":w}
    lines_out.append(ln); C["lines"].append(dict(ln,id="nL%03d"%seq[0])); add_extra(net,lay,ln["u1"],ln["v1"],ln["u2"],ln["v2"],w)
    R.rebuild(); print("   stub",why,ln); return ln
def escapes(net, pad, lay, maxn=6):
    import math as M
    px,py=pad["u"],pad["v"]; out=[]
    for r in (0.85,1.05,1.3,1.6,2.0,2.4):
        for ang in range(0,360,10):
            a=M.radians(ang); eu,ev=px+r*M.cos(a),py+r*M.sin(a)
            if not (0.5<=eu<=71.5 and 0.5<=ev<=35.5): continue
            g,blk=R.check_seg(net,lay,px,py,eu,ev,10,clear=0.1005)
            if g>=0.1005: out.append((r,round(eu,2),round(ev,2)))
    out.sort()
    return out[:maxn]

# 1) SCL: U1.17 (F) <-> U12.13 (B)
#    U1.17 在模块焊盘环内（网格孤立）：复刻原设计，用 pad 上方过孔 (28.6,18.8) 下到内层再走；
#    U12.13 用左侧 escape 短桩 (5.09,25.7)->(4.24,25.7)
def add_via(net,u,v,why=""):
    seq[0]+=1
    vn={"net":net,"u":round(u,2),"v":round(v,2),"d":23.622,"h":11.811}
    vias_out.append(vn); C["vias"].append(dict(vn,id="nV%03d"%seq[0]))
    for lay2 in R.LAYERS: extra.append((lay2,"circ",net,(vn["u"],vn["v"],23.622*R.MIL/2),"virt"))
    add_blk_via(vn["u"],vn["v"]); R.rebuild(); print("   via",why,vn); return vn
vpt=(28.6,18.8)
print("SCL via gap:",round(R.check_via("IMU_SCL",vpt[0],vpt[1],clear=0.1001)[0],3), "stub gaps:",
      round(R.check_seg("IMU_SCL",1,28.55,20.02,vpt[0],vpt[1],10,clear=0.1005)[0],3),
      round(R.check_seg("IMU_SCL",2,5.09,25.7,4.24,25.7,10,clear=0.1005)[0],3))
esc12=escapes("IMU_SCL", P("U12","13"), 2)[0]
print("U12.13 escape:",esc12)
R.comp_face["__V15__"]=15
done=False
for lstart in (15,16,18,17):
    R.comp_face["__V15__"]=lstart
    for pf in (None,):
        res=R.connect("IMU_SCL",{"ref":"__V15__","num":"v","u":vpt[0],"v":vpt[1]},{"ref":"__S2__","num":"b","u":esc12[1],"v":esc12[2]},prefer_layer=pf,via_cost=14,prefer_cost=1.5,extra=extra,w_mil=10)
        if res and commit(res,"IMU_SCL",tag="SCL bridge via lay%d"%lstart):
            add_line("IMU_SCL",1,28.55,20.02,vpt[0],vpt[1],why="U1.17->via")
            add_via("IMU_SCL",vpt[0],vpt[1],why="U1.17 via")
            add_line("IMU_SCL",2,5.09,25.7,esc12[1],esc12[2],why="U12.13 escape")
            done=True; break
    if done: break
print("SCL bridge done:",done)
if done: print("SCL comps now:",len(R.net_components("IMU_SCL")))
if done and len(R.net_components("IMU_SCL"))>1:
    R.comp_face["__V1__"]=15; fin=False
    for (tx,ty,tl) in [(51.4,5.0,1),(49.9,3.75,1),(63.15,12.5,1),(57.15,12.5,1)]:
        if fin: break
        R.comp_face["__T1__"]=tl
        for pf in (None,17,16,15,18):
            extra_nb=[e for e in extra if e[2]!="__BLK__"]
            res=R.connect("IMU_SCL",{"ref":"__V1__","num":"a","u":26.65,"v":16.75},{"ref":"__T1__","num":"b","u":tx,"v":ty},prefer_layer=pf,via_cost=14,prefer_cost=1.5,extra=extra_nb,w_mil=10)
            if res and commit(res,"IMU_SCL",tag="SCL-finish ->(%s,%s)lay%s"%(tx,ty,tl)): fin=True; break
    print("SCL finish:",fin)

# 2) 3V3: U13.4 -> straight stub to C38.1 pad (same net, directly below)
g,blk=R.check_seg("3V3",2,63.08,14.25,63.08,15.5,10,clear=0.1005)
print("U13.4->C38.1 stub gap",round(g,3),blk if g<0.1005 else "")
if g>=0.1005: add_line("3V3",2,63.08,14.25,63.08,15.5,why="U13.4->C38.1")

# 3) 3V3: U12.8 & U12.12 escape + fanout via
for tagr in fa[:]:
    if tagr in ("U13.4",): continue
    r_,n_=tagr.split("."); pad=P(r_,n_)
    es=escapes("3V3", pad, 2)
    ok=False
    for (rr,ex,ey) in es:
        if ok: break
        fs={"ref":"__S__","num":"x","u":ex,"v":ey}
        for (du,dv) in off:
            pb={"ref":"__P18__","num":"x","u":round(pad["u"]+du,2),"v":round(pad["v"]+dv,2)}
            res=R.connect("3V3",fs,pb,prefer_layer=2,via_cost=14,prefer_cost=1.5,extra=extra,w_mil=10)
            if res and commit(res,"3V3",tag="3V3 fanout %s via stub"%tagr):
                add_line("3V3",2,pad["u"],pad["v"],ex,ey,why="%s escape"%tagr)
                ok=True; break
    print("3V3 fix",tagr,ok)

# --- checks
bad=[]
for ln in lines_out:
    g,blk=R.check_seg(ln["net"],ln["lay"],ln["u1"],ln["v1"],ln["u2"],ln["v2"],ln["w"],clear=0.1001)
    if g<0.0999: bad.append(("L",ln,round(g,3),str(blk)[:60]))
for vn in vias_out:
    g,blk=R.check_via(vn["net"],vn["u"],vn["v"],clear=0.1001)
    if g<0.0999: bad.append(("V",vn,round(g,3),str(blk)[:60]))
hh=[]; allv=[(v["u"],v["v"],v["net"]) for v in C["vias"]]
for vn in vias_out:
    for (x,y,net) in allv:
        if abs(vn["u"]-x)<1e-6 and abs(vn["v"]-y)<1e-6: continue
        d=math.hypot(vn["u"]-x,vn["v"]-y)
        if d<0.60: hh.append(((vn["u"],vn["v"]),(x,y,net),round(d,2)))
print("bad gaps:",len(bad),bad[:5]); print("hole-hole:",hh[:6])
print("final comps:", {n:len(R.net_components(n)) for n in ("IMU_SCL","IMU_SDA","IMU_CAP","3V3")})
json.dump({"dels":sorted(dels),"delv":sorted(delv),"lines":lines_out,"vias":vias_out},open(os.path.join(HERE,"optR2_edits_e.json"),"w",encoding="utf-8"),ensure_ascii=False)
print("written optR2_edits_e.json lines",len(lines_out),"vias",len(vias_out))

