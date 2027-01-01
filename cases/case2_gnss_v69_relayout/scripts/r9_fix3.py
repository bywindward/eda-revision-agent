# -*- coding: utf-8 -*-
"""R8-3: 全板 90° 拐角倒 45° 斜角（自动缩短斜角直到净空>=0.095）"""
import json,sys,math,collections,importlib.util
spec=importlib.util.spec_from_file_location('R','r9_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
R.HOLE_RHO=[(69.84,25.05,0.50),(60.84,33.35,0.40),(64.0,33.7,0.45),(67.0,33.7,0.45),(45.65,32.80,0.50),(53.65,32.80,0.50),(38.98,30.25,0.65),(33.02,30.25,0.65)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
C=R.init('dump_R9_final.json')
corners=json.load(open('_corners_r9.json',encoding='utf-8'))
lines={l['id']:l for l in C['lines']}
def key(x,y): return (round(x,2),round(y,2))
chosen=[]; skip=[]; EXTRA=[]
for c in corners:
    P=tuple(c['P']); A=tuple(c['A']); B=tuple(c['B'])
    v1=(A[0]-P[0],A[1]-P[1]); v2=(B[0]-P[0],B[1]-P[1])
    n1=math.hypot(*v1); n2=math.hypot(*v2); d1=(v1[0]/n1,v1[1]/n1); d2=(v2[0]/n2,v2[1]/n2)
    lmax=min(0.42*min(n1,n2),0.55)
    w=max(lines[c['la']]['w'],lines[c['lb']]['w'])
    ok=None
    for l in [lmax, lmax*0.75, lmax*0.55, lmax*0.4, lmax*0.28, lmax*0.18, lmax*0.1]:
        if l<0.035: continue
        P1=(round(P[0]+d1[0]*l,2), round(P[1]+d1[1]*l,2))
        P2=(round(P[0]+d2[0]*l,2), round(P[1]+d2[1]*l,2))
        if P1==P or P2==P or P1==P2: continue
        wc,bad=R.check_seg(c['net'],c['lay'],P1[0],P1[1],P2[0],P2[1],w,extra=EXTRA)
        if wc>=0.095:
            ok=(l,P1,P2,wc); break
    if not ok:
        skip.append(c); print('SKIP',c['net'],'L%d'%c['lay'],P,'no bevel clear (orig lmax %.2f)'%lmax); continue
    l,P1,P2,wc=ok
    chosen.append(dict(c,P1=P1,P2=P2,l=round(l,3),wc=round(wc,3)))
    EXTRA.append((c['lay'],'seg',c['net'],(P1[0],P1[1],P2[0],P2[1],w*R.MIL),'bev'))
print('chosen',len(chosen),'skip',len(skip))
mods={}; bevels=[]; FAIL=[]
for c in chosen:
    P=tuple(c['P']); P1=tuple(c['P1']); P2=tuple(c['P2'])
    for lid,newP in ((c['la'],P1),(c['lb'],P2)):
        l=lines[lid]
        if lid not in mods: mods[lid]=[l['u1'],l['v1'],l['u2'],l['v2']]
        m=mods[lid]
        if key(m[0],m[1])==P: m[0],m[1]=newP
        elif key(m[2],m[3])==P: m[2],m[3]=newP
        else: FAIL.append(('endpoint',lid,P,m))
    w=max(lines[c['la']]['w'],lines[c['lb']]['w'])
    bevels.append(dict(net=c['net'],lay=c['lay'],u1=P1[0],v1=P1[1],u2=P2[0],v2=P2[1],w=w))
DEL=sorted(mods.keys()); NEW=[]
for lid,m in mods.items():
    l=lines[lid]
    if abs(m[0]-m[2])<0.005 and abs(m[1]-m[3])<0.005: continue
    NEW.append(dict(net=l['net'],lay=l['lay'],u1=m[0],v1=m[1],u2=m[2],v2=m[3],w=l['w']))
NEW+=bevels
print('del',len(DEL),'new',len(NEW),'bevels',len(bevels),'fails',len(FAIL))
json.dump({'dels':DEL,'lines':NEW,'vias':[]},open('edits_r9c.json','w',encoding='utf-8'),ensure_ascii=False)
json.dump({'corners':len(chosen),'skipped':[dict(net=s['net'],lay=s['lay'],P=s['P']) for s in skip],'del':len(DEL),'new':len(NEW),'fails':FAIL},open('r9_fix3_report.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
