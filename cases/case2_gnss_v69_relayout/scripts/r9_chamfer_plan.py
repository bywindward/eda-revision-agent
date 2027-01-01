# -*- coding: utf-8 -*-
import json,sys,math,collections,importlib.util
spec=importlib.util.spec_from_file_location('R','r9_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
R.HOLE_RHO=[(69.84,25.05,0.50),(60.84,33.35,0.40),(64.0,33.7,0.45),(67.0,33.7,0.45),(45.65,32.80,0.50),(53.65,32.80,0.50),(38.98,30.25,0.65),(33.02,30.25,0.65)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
C=R.init(sys.argv[1] if len(sys.argv)>1 else 'dump_R9_final.json')
def key(x,y): return (round(x+0.0,2),round(y+0.0,2))
padpos=collections.defaultdict(list); viapos=collections.defaultdict(list)
for p in C['pads']:
    if p['net']: padpos[p['net']].append(p)
for v in C['vias']:
    if v['net']: viapos[v['net']].append(v)
def protected(net,pt):
    u,v=pt
    for p in padpos[net]:
        r=R.rect_of(p)
        if r[0]-0.03<=u<=r[2]+0.03 and r[1]-0.03<=v<=r[3]+0.03: return True
    for x in viapos[net]:
        if math.hypot(u-x['u'],v-x['v'])<=x['d']/2*R.MIL+0.03: return True
    return False
# process line by line with corner info
lines={l['id']:l for l in C['lines']}
# group segment endpoints
bygl=collections.defaultdict(list)
for l in C['lines']:
    if not l['net']: continue
    bygl[(l['net'],l['lay'])].append(l)
corners=[]; corner_by_line=collections.defaultdict(list)
for (net,lay),ls in bygl.items():
    inc=collections.defaultdict(list)
    for l in ls:
        a=key(l['u1'],l['v1']); b=key(l['u2'],l['v2'])
        if a==b: continue
        inc[a].append((b,l)); inc[b].append((a,l))
    for pt,lst in inc.items():
        if len(lst)!=2: continue
        if protected(net,pt): continue
        A=lst[0][0]; B=lst[1][0]; pA=lst[0][1]; pB=lst[1][1]
        v1=(A[0]-pt[0],A[1]-pt[1]); v2=(B[0]-pt[0],B[1]-pt[1])
        n1=math.hypot(*v1); n2=math.hypot(*v2)
        if n1<1e-6 or n2<1e-6: continue
        cosang=max(-1,min(1,(v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)))
        ang=math.degrees(math.acos(cosang))
        if abs(ang-90)>2: continue
        lmin=min(n1,n2)
        l=min(0.42*lmin, 0.55)
        if l<0.035:
            print('MICRO',net,'L%d'%lay,pt,'neighbors len %.3f %.3f'%(n1,n2),A,B)
            continue
        d1=(v1[0]/n1,v1[1]/n1); d2=(v2[0]/n2,v2[1]/n2)
        P1=(round(pt[0]+d1[0]*l,2), round(pt[1]+d1[1]*l,2))
        P2=(round(pt[0]+d2[0]*l,2), round(pt[1]+d2[1]*l,2))
        if P1==pt or P2==pt or P1==P2:
            print('SKIPZERO',net,lay,pt,l); continue
        cid=len(corners); corners.append(dict(net=net,lay=lay,P=pt,P1=P1,P2=P2,A=A,B=B,l=round(l,3),ang=round(ang,2),la=pA['id'],lb=pB['id']))
print('corners planned',len(corners))
print(collections.Counter(c['net'] for c in corners).most_common(15))
json.dump(corners,open('_corners_r9.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
