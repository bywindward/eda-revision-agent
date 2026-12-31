# -*- coding: utf-8 -*-
"""R8-5: VSYS R45/R46 区绕GND孔改干净45°；并给3处残余近90°(85~95°)小角倒角"""
import json,sys,math,importlib.util
spec=importlib.util.spec_from_file_location('R','r7_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
R.HOLE_RHO=[(69.84,25.05,0.50),(60.84,33.35,0.40),(64.0,33.7,0.45),(67.0,33.7,0.45),(45.65,32.80,0.50),(53.65,32.80,0.50),(38.98,30.25,0.65),(33.02,30.25,0.65)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
C=R.init('dump_R8_final.json')
DEL=[]; NEW=[]
def key(x,y): return (round(x+0.0,2),round(y+0.0,2))
# 1) VSYS R45/R46 F-layer re-route
old=[(70.51,11.3,70.4,11.5),(70.4,11.5,70.65,11.5),(70.65,11.5,70.65,12.14),(70.65,12.14,70.55,12.25),(70.55,12.25,70.4,12.25),(70.4,12.25,70.51,13.8)]
for (u1,v1,u2,v2) in old:
    hit=None
    for l in C['lines']:
        if l['net']=='VSYS' and l['lay']==1 and l['id'] not in DEL:
            if (abs(l['u1']-u1)<0.02 and abs(l['v1']-v1)<0.02 and abs(l['u2']-u2)<0.02 and abs(l['v2']-v2)<0.02) or (abs(l['u1']-u2)<0.02 and abs(l['v1']-v2)<0.02 and abs(l['u2']-u1)<0.02 and abs(l['v2']-v1)<0.02): hit=l; break
    if hit: DEL.append(hit['id'])
    else: print('MISS VSYS',u1,v1,u2,v2)
new_vs=[(70.51,11.3,70.85,11.64),(70.85,11.64,70.85,12.46),(70.85,12.46,70.51,12.8),(70.51,12.8,70.51,13.8)]
for s in new_vs:
    w,b=R.check_seg('VSYS',1,*s,10.0); print('VSYS',s,'%.3f'%w,b[:3])
    NEW.append(dict(net='VSYS',lay=1,u1=s[0],v1=s[1],u2=s[2],v2=s[3],w=10))
C['lines']=[l for l in C['lines'] if l['id'] not in DEL]
for r in NEW: C['lines'].append(dict(r,id='tmp%d'%len(C['lines'])))
R.C=C; R.rebuild()
# 2) near-90 chamfer for unprotected corners 75<ang<105
import collections
padpos=collections.defaultdict(list); viapos=collections.defaultdict(list)
for p in C['pads']:
    if p['net']: padpos[p['net']].append(p)
for v in C['vias']:
    if v['net']: viapos[v['net']].append(v)
def ext(p):
    pd=p['pad']; rot=float(p.get('rot') or 0)%180
    if len(pd)>=3 and isinstance(pd[1],(int,float)):
        a,b=pd[1]*R.MIL,pd[2]*R.MIL
        return (a,b) if abs(rot-90)<1 else (b,a)
    return (0.6,0.6)
def prot(net,pt):
    u,v=pt
    for p in padpos[net]:
        eu,ev=ext(p)
        if u>=p['u']-eu/2-0.03 and u<=p['u']+eu/2+0.03 and v>=p['v']-ev/2-0.03 and v<=p['v']+ev/2+0.03: return True
    for x in viapos[net]:
        if math.hypot(u-x['u'],v-x['v'])<=x['d']/2*R.MIL+0.03: return True
    return False
lines={l['id']:l for l in C['lines']}
G=collections.defaultdict(list)
for l in C['lines']:
    if l['net']: G[(l['net'],l['lay'])].append(l)
cands=[]
for (net,lay),ls in G.items():
    inc=collections.defaultdict(list)
    for l in ls:
        a=key(l['u1'],l['v1']); b=key(l['u2'],l['v2'])
        if a==b: continue
        inc[a].append((b,l)); inc[b].append((a,l))
    for pt,lst in inc.items():
        if len(lst)!=2 or prot(net,pt): continue
        A=lst[0][0];B=lst[1][0]; n1=math.hypot(A[0]-pt[0],A[1]-pt[1]); n2=math.hypot(B[0]-pt[0],B[1]-pt[1])
        if n1<1e-6 or n2<1e-6: continue
        ang=math.degrees(math.acos(max(-1,min(1,((A[0]-pt[0])*(B[0]-pt[0])+(A[1]-pt[1])*(B[1]-pt[1]))/(n1*n2)))))
        if 75<ang<105:
            cands.append((net,lay,pt,A,B,lst[0][1]['id'],lst[1][1]['id'],n1,n2,ang))
print('near90 cands',len(cands))
mods={}; bevels=[]
for (net,lay,P,A,B,la,lb,n1,n2,ang) in cands:
    P=tuple(P);A=tuple(A);B=tuple(B)
    d1=((A[0]-P[0])/n1,(A[1]-P[1])/n1); d2=((B[0]-P[0])/n2,(B[1]-P[1])/n2)
    lmax=min(0.42*min(n1,n2),0.45); ok=None
    for l in [lmax,lmax*0.7,lmax*0.5,lmax*0.32,lmax*0.2,lmax*0.1]:
        if l<0.04: continue
        P1=(round(P[0]+d1[0]*l,2),round(P[1]+d1[1]*l,2)); P2=(round(P[0]+d2[0]*l,2),round(P[1]+d2[1]*l,2))
        if P1==P or P2==P or P1==P2: continue
        w=max(lines[la]['w'],lines[lb]['w'])
        wc,bad=R.check_seg(net,lay,P1[0],P1[1],P2[0],P2[1],w)
        if wc>=0.095: ok=(l,P1,P2,w,wc); break
    if not ok: print('NEAR90 SKIP',net,lay,P,ang); continue
    l,P1,P2,w,wc=ok
    print('NEAR90 chamfer',net,'L%d'%lay,P,'ang%.1f'%ang,'l%.2f'%l,'w%.3f'%wc)
    for lid,newP in ((la,P1),(lb,P2)):
        L=lines[lid]
        if lid not in mods: mods[lid]=[L['u1'],L['v1'],L['u2'],L['v2']]
        m=mods[lid]
        if key(m[0],m[1])==P: m[0],m[1]=newP
        elif key(m[2],m[3])==P: m[2],m[3]=newP
        else: print('ENDMISS',lid,P,m)
    bevels.append(dict(net=net,lay=lay,u1=P1[0],v1=P1[1],u2=P2[0],v2=P2[1],w=w))
for lid,m in mods.items():
    L=lines[lid]
    if lid in DEL: continue
    DEL.append(lid)
    if abs(m[0]-m[2])<0.005 and abs(m[1]-m[3])<0.005: continue
    NEW.append(dict(net=L['net'],lay=L['lay'],u1=m[0],v1=m[1],u2=m[2],v2=m[3],w=L['w']))
NEW+=bevels
print('total del',len(DEL),'new',len(NEW))
json.dump({'dels':DEL,'lines':NEW,'vias':[]},open('edits_r8e.json','w',encoding='utf-8'),ensure_ascii=False)
