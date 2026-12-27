# -*- coding: utf-8 -*-
"""R2 空位扫描：给定层/区域/所需矩形(hw,hh=半宽半高)/安全距，找无碰撞候选中心"""
import sys, math
sys.path.insert(0, r"C:\Users\Administrator\.qwenworkcn\workspace\my4jkefx3ctbkuoe\work")
import optR2_occ as O

def local_blockers(layer, u0, u1, v0, v1):
    P=[]; L=[]; V=[]; H=[]
    for p in O.C["pads"]:
        lays=[1,2,15,16,17,18] if O.is_tht(p) else [O.face.get(p["ref"],1)]
        if layer not in lays: continue
        r=O.pad_rect(p)
        if r[2]<u0-3 or r[0]>u1+3 or r[3]<v0-3 or r[1]>v1+3: continue
        P.append((r,p["ref"]+"."+str(p["num"]),p["net"]))
    for l in O.C["lines"]:
        if l["lay"]!=layer: continue
        if max(l["u1"],l["u2"])<u0-3 or min(l["u1"],l["u2"])>u1+3 or max(l["v1"],l["v2"])<v0-3 or min(l["v1"],l["v2"])>v1+3: continue
        L.append((l["u1"],l["v1"],l["u2"],l["v2"],l["w"]*O.MIL/2,l["net"],l["id"][-6:]))
    for vv in O.C["vias"]:
        if vv["u"]<u0-3 or vv["u"]>u1+3 or vv["v"]<v0-3 or vv["v"]>v1+3: continue
        V.append((vv["u"],vv["v"],vv["d"]*O.MIL/2,vv["net"],vv["id"][-6:]))
    for h in O.HOLES: H.append(h)
    return P,L,V,H

def dist(bl, u, v, skip_nets=()):
    P,L,V,H=bl; best=1e9; who=None
    for r,nm,net in P:
        if net in skip_nets: continue
        d=O.rect_dist(u,v,r)
        if d<best: best=d; who=("PAD",nm,net)
    for x1,y1,x2,y2,hw,net,tid in L:
        if net in skip_nets: continue
        d=O.pt_seg(u,v,x1,y1,x2,y2)-hw
        if d<best: best=d; who=("LINE",net,tid)
    for x,y,r,net,tid in V:
        if net in skip_nets: continue
        d=math.hypot(u-x,v-y)-r
        if d<best: best=d; who=("VIA",net,tid)
    for hu,hv,hr in H:
        d=math.hypot(u-hu,v-hv)-hr
        if d<best: best=d; who=("HOLE",round(hu,2),round(hv,2))
    return best, who

def rect_clear(bl, cu, cv, hw, hh, margin, step=0.2, skip_nets=()):
    """returns min clearance over rect grid; rect = (cu±hw, cv±hh)"""
    nu=max(2,int(round(2*hw/step))+1); nv=max(2,int(round(2*hh/step))+1)
    mn=1e9; ww=None
    for i in range(nu):
        u=cu-hw+2*hw*i/(nu-1)
        for j in range(nv):
            v=cv-hh+2*hh*j/(nv-1)
            d,w=dist(bl,u,v,skip_nets)
            if d<mn: mn=d; ww=w
    return mn, ww

def scan(layer, u0,u1,v0,v1, hw, hh, margin, step=0.5, skip_nets=()):
    bl=local_blockers(layer,u0,u1,v0,v1)
    out=[]
    cu=u0
    while cu<=u1+1e-9:
        cv=v0
        while cv<=v1+1e-9:
            d,w=rect_clear(bl,cu,cv,hw,hh,margin,0.25,skip_nets)
            if d>=margin: out.append((round(cu,2),round(cv,2),round(d,2),""))
            cv+=step
        cu+=step
    return out, bl

if __name__=="__main__":
    def show(title, layer, u0,u1,v0,v1, hw,hh, margin=0.15):
        res,_=scan(layer,u0,u1,v0,v1,hw,hh,margin,0.25)
        print("== %s: layer=%s zone u[%.1f,%.1f] v[%.1f,%.1f] rect %.1fx%.1f margin %.2f → %d free centers"%(
            title,layer,u0,u1,v0,v1,hw*2,hh*2,margin,len(res)))
        if res:
            # cluster print: top few + bounding
            res.sort(key=lambda x:(-x[2],x[0],x[1]))
            print("   best:",res[:8])
        return res
    # 1) L2 (4x4): rot90 pads horizontal: footprint bbox u±1.7, v±2.0
    show("L2新位(近U3,竖放)", 2, 12.0,16.0, 2.0,3.8, 1.72,2.05, 0.15)
    # 2) C23 F面 near pin2 vertical 0603
    show("C23(F面近pin2,竖)", 1, 21.0,23.8, 1.5,8.0, 0.52,0.98, 0.15)
    # 3) C9/C10/C11 B面 near pin2
    show("C9-11(B面近pin2,竖)", 2, 24.2,30.0, 1.0,8.0, 0.52,0.98, 0.15)
    show("C9-11(B面pin2左,竖)", 2, 20.5,24.0, 1.0,8.0, 0.52,0.98, 0.15)
    # 4) C19-21 F面 U8 42/43 旁
    show("C19-21(F面U8左侧,竖)", 1, 0.6,2.75, 10.0,19.5, 0.52,0.98, 0.15)
    show("C19-21(B面U8左侧,竖)", 2, 0.6,4.0, 10.0,20.0, 0.52,0.98, 0.15)
