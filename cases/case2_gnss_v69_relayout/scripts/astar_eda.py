# -*- coding: utf-8 -*-
import json, math, heapq, sys
import numpy as np
import planner as P

C=P.C; OBS=P.OBS; HOLES=P.HOLES
U0,U1_,V0,V1_=0.4,71.5,0.5,35.6
RES=0.25
NU=int((U1_-U0)/RES)+1; NV=int((V1_-V0)/RES)+1
CLEAR=0.13; HW=10*P.MIL/2  # trace edges
VIA_R=23.622*P.MIL/2; VIA_HOLE=11.811*P.MIL/2
LAYERS=[1,2,15,16,17,18]
IGNORE=set()   # F,B,In2,In3 (avoid In1 GND / In4 3V3 planes)
LIDX={l:i for i,l in enumerate(LAYERS)}

def grid_coords():
    uu=U0+np.arange(NU)*RES; vv=V0+np.arange(NV)*RES
    return np.meshgrid(uu,vv,indexing='ij')  # shapes (NU,NV)

UU,VV=grid_coords()

def seg_dist_grid(x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    if L==0: return np.hypot(UU-x1,VV-y1)
    t=np.clip(((UU-x1)*dx+(VV-y1)*dy)/L,0,1)
    return np.hypot(UU-(x1+t*dx),VV-(y1+t*dy))

def rect_dist_grid(x0,y0,x1,y1):
    dx=np.maximum(np.maximum(x0-UU,0),UU-x1); dy=np.maximum(np.maximum(y0-VV,0),VV-y1)
    return np.hypot(dx,dy)

def build_blocked(net, extra=()):
    """block[L] (NU,NV) bool for trace centerline on routing layer L; vblock[L] shared via-mask (vias see all layers)"""
    block={l:np.zeros((NU,NV),bool) for l in LAYERS}
    vmask=np.zeros((NU,NV),bool)
    # holes: all nets, all layers
    for (hx,hy,hr) in HOLES:
        d=np.hypot(UU-hx,VV-hy)-hr
        m=d < CLEAR+HW
        for l in LAYERS: block[l]|=m
        vmask |= (d < 0.10+VIA_R)
    items=[]
    for l in OBS:
        for kind,on,geom,lab in OBS.get(l,[]):
            if on==net: continue
            if lab.startswith('L:') and lab[2:] in IGNORE: continue
            items.append((l,kind,on,geom,lab))
    for it in extra:
        if it[2]==net: continue
        items.append(it)
    for l,kind,on,geom,lab in items:
        if kind=='seg':
            x1,y1,x2,y2,ow=geom
            if max(x1,x2)<U0-2 or min(x1,x2)>U1_+2 or max(y1,y2)<V0-2 or min(y1,y2)>V1_+2: continue
            need=CLEAR+HW+ow/2
            iu0=max(0,int((min(x1,x2)-need-U0)/RES)); iu1=min(NU,int((max(x1,x2)+need-U0)/RES)+2)
            iv0=max(0,int((min(y1,y2)-need-V0)/RES)); iv1=min(NV,int((max(y1,y2)+need-V0)/RES)+2)
            if iu1<=iu0 or iv1<=iv0: continue
            sub_u=UU[iu0:iu1,iv0:iv1]; sub_v=VV[iu0:iu1,iv0:iv1]
            dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
            if L==0: d=np.hypot(sub_u-x1,sub_v-y1)
            else:
                t=np.clip(((sub_u-x1)*dx+(sub_v-y1)*dy)/L,0,1)
                d=np.hypot(sub_u-(x1+t*dx),sub_v-(y1+t*dy))
            if l in LIDX: block[l][iu0:iu1,iv0:iv1] |= (d < need)
            vmask[iu0:iu1,iv0:iv1] |= (d < 0.10+VIA_R+ow/2)
        elif kind=='circ':
            cx,cy,r=geom
            need=CLEAR+HW+r
            iu0=max(0,int((cx-need-U0)/RES)); iu1=min(NU,int((cx+need-U0)/RES)+2)
            iv0=max(0,int((cy-need-V0)/RES)); iv1=min(NV,int((cy+need-V0)/RES)+2)
            if iu1<=iu0 or iv1<=iv0: continue
            d=np.hypot(UU[iu0:iu1,iv0:iv1]-cx,VV[iu0:iu1,iv0:iv1]-cy)
            if l in LIDX: block[l][iu0:iu1,iv0:iv1] |= (d < need)
            vmask[iu0:iu1,iv0:iv1] |= (d < 0.10+VIA_R+r)
        else:
            x0,y0,x1,y1=geom
            need=CLEAR+HW
            iu0=max(0,int((x0-need-U0)/RES)); iu1=min(NU,int((x1+need-U0)/RES)+2)
            iv0=max(0,int((y0-need-V0)/RES)); iv1=min(NV,int((y1+need-V0)/RES)+2)
            if iu1<=iu0 or iv1<=iv0: continue
            sub_u=UU[iu0:iu1,iv0:iv1]; sub_v=VV[iu0:iu1,iv0:iv1]
            dx=np.maximum(np.maximum(x0-sub_u,0),sub_u-x1); dy=np.maximum(np.maximum(y0-sub_v,0),sub_v-y1)
            d=np.hypot(dx,dy)
            if l in LIDX: block[l][iu0:iu1,iv0:iv1] |= (d < need)
            vmask[iu0:iu1,iv0:iv1] |= (d < 0.10+VIA_R)
    vblock={l:vmask for l in LAYERS}
    return block,vblock

def seg_add(extra,net,lay,u1,v1,u2,v2,w=10):
    extra.append((lay,'seg',net,(u1,v1,u2,v2,w*P.MIL),'virt'))

def astar(block,vblock,start,goal,net,layers=LAYERS,prefer_layer=None,via_cost=14,extra_layers_weight=None,prefer_cost=1.5,start_face=None):
    """start/goal: list of (layer,iu,iv) allowed starts/goals"""
    su,sv=start; gu,gv=goal
    # check goal free
    best=None
    pq=[]; dist={}
    for li,l in enumerate(LAYERS):
        if l not in layers: continue
        if block[l][su,sv] and l!=start_face: continue
        st=(l,su,sv)
        c=0
        dist[st]=c; heapq.heappush(pq,(c+abs(su-gu)+abs(sv-gv), c, st))
    goal_set={(l,gu,gv) for l in layers}
    while pq:
        f,c,cur=heapq.heappop(pq)
        if c>dist.get(cur,1e18): continue
        l,iu,iv=cur
        if (l,iu,iv) in goal_set:
            # reconstruct
            path=[(l,iu,iv)]
            while cur in PARENT: cur=PARENT[cur]; path.append(cur)
            path.reverse(); return path
        # moves
        for du,dv in ((1,0),(-1,0),(0,1),(0,-1)):
            jiu,jiv=iu+du,iv+dv
            if not (0<=jiu<NU and 0<=jiv<NV): continue
            if block[l][jiu,jiv]: continue
            extra_w=0
            if prefer_layer is not None and l!=prefer_layer: extra_w=prefer_cost
            nc=c+1+extra_w
            ns=(l,jiu,jiv)
            if nc<dist.get(ns,1e18):
                dist[ns]=nc; PARENT[ns]=cur; heapq.heappush(pq,(nc+abs(jiu-gu)+abs(jiv-gv), nc, ns))
        # layer change
        if not vblock[l][iu,iv]:
            for l2 in layers:
                if l2==l: continue
                if vblock[l2][iu,iv]: continue
                nc=c+via_cost+(4 if (prefer_layer is not None and l2!=prefer_layer and l!=prefer_layer) else 0)
                ns=(l2,iu,iv)
                if nc<dist.get(ns,1e18):
                    dist[ns]=nc; PARENT[ns]=cur; heapq.heappush(pq,(nc+abs(iu-gu)+abs(iv-gv), nc, ns))
    return None

# global PARENT fix
PARENT={}
def find_path(net,pa,pb,prefer_layer=None,via_cost=14,extra=None,tag='',prefer_cost=1.5):
    global PARENT
    block,vblock=build_blocked(net, extra or ())
    ua,va=pa['u'],pa['v']; ub,vb=pb['u'],pb['v']
    sua=min(NU-1,max(0,int(round((ua-U0)/RES)))); sva=min(NV-1,max(0,int(round((va-V0)/RES))))
    sub=min(NU-1,max(0,int(round((ub-U0)/RES)))); svb=min(NV-1,max(0,int(round((vb-V0)/RES))))
    PARENT={}
    sf=P.comp_face.get(pa['ref'],1); ef=P.comp_face.get(pb['ref'],1)
    if sf not in LAYERS: sf=1
    if ef not in LAYERS: ef=2
    block[sf][sua,sva]=False; block[ef][sub,svb]=False
    # temporarily constrain start/goal layers by blocking others at those cells
    for l in LAYERS:
        if l!=sf: block[l][sua,sva]=True
        if l!=ef: block[l][sub,svb]=True
    path=astar(block,vblock,(sua,sva),(sub,svb),net,layers=LAYERS,prefer_layer=prefer_layer,via_cost=via_cost,prefer_cost=prefer_cost,start_face=sf)
    if not path: return None
    # convert to segments + vias
    segs=[]; vias=[]
    def mm(iu,iv): return (round(U0+iu*RES,2), round(V0+iv*RES,2))
    pts=[]
    for (l,iu,iv) in path:
        pts.append((l,iu,iv))
    # group consecutive same-layer runs into segments between turn points and vias
    i=0
    cur_l,cu,cv=pts[0]; run_start=(cu,cv); last=(cu,cv); dir_=None
    segs=[]; vias=[]
    for k in range(1,len(pts)):
        l,iu,iv=pts[k]
        if l!=cur_l:
            # end run at last
            if last!=run_start: segs.append((cur_l,*mm(*run_start),*mm(*last)))
            vias.append((cur_l,mm(*last),l))
            cur_l=l; run_start=(iu,iv); last=(iu,iv); dir_=None; continue
        d=(iu-last[0], iv-last[1])
        if dir_ is not None and d!=dir_:
            segs.append((cur_l,*mm(*run_start),*mm(*last)))
            run_start=last
        dir_=d; last=(iu,iv)
    if last!=run_start: segs.append((cur_l,*mm(*run_start),*mm(*last)))
    # prepend precise pad endpoints: snap first/last to pad centers if same layer
    return {'segs':segs,'vias':vias,'pads':[(pa['ref'],pa['num'],pa['layers'] if 'layers' in pa else None),(pb['ref'],pb['num'],None)],'start_pad':(round(ua,2),round(va,2)),'end_pad':(round(ub,2),round(vb,2)),'start_face':P.comp_face.get(pa['ref'],1),'end_face':P.comp_face.get(pb['ref'],1)}

def connect(net,padA,padB,prefer_layer=None,via_cost=14,extra=None,prefer_cost=1.5):
    res=find_path(net,padA,padB,prefer_layer=prefer_layer,via_cost=via_cost,extra=extra,prefer_cost=prefer_cost)
    if not res: return None
    # adjust first/last seg to start/end at pad centers on their face layer if first seg layer matches face
    segs=res['segs']
    ua,va=round(padA['u'],2),round(padA['v'],2); ub,vb=round(padB['u'],2),round(padB['v'],2)
    if segs:
        l,u1,v1,u2,v2=segs[0]
        if l==res['start_face']:
            segs[0]=(l,ua,va,u2,v2)
        else:
            segs.insert(0,(res['start_face'],ua,va,ua,va))
        l,u1,v1,u2,v2=segs[-1]
        if l==res['end_face']:
            segs[-1]=(l,u1,v1,ub,vb)
        else:
            segs.append((res['end_face'],ub,vb,ub,vb))
    # verify with planner check_seg
    return res

if __name__=='__main__':
    print('grid',NU,NV,'cells',NU*NV)
