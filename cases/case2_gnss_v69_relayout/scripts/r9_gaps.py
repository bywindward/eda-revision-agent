# -*- coding: utf-8 -*-
import json,math,collections,sys
MIL=39.3701
p=sys.argv[1] if len(sys.argv)>1 else 'WORK_R9G/pcb/pcb1.epcb2'
raw=open(p,encoding='utf-8',errors='replace').read().split('\n')
def jp(s):
    i=s.find('||')
    if i<0: return None,None
    try: return json.loads(s[:i]), json.loads(s[i+2:].rstrip('|'))
    except Exception: return None,None
docs=[];cur=None
for ln in raw:
    if '||' not in ln: continue
    h,b=jp(ln)
    if h is None: continue
    if h.get('type')=='DOCHEAD': cur={'head':b,'items':[]}; docs.append(cur)
    elif cur is not None: cur['items'].append((h,b))
attrs={};comps={};fps={}
for d in docs:
    if d['head'].get('docType')=='PCB':
        for h,b in d['items']:
            if h.get('type')=='ATTR' and b and b.get('key') in ('Designator','Footprint'): attrs.setdefault(b.get('parentId'),{})[b['key']]=b.get('value')
            if h.get('type')=='COMPONENT' and b: comps[h.get('id')]=b
    elif d['head'].get('docType')=='FOOTPRINT':
        fps[d['head'].get('uuid')]=d['items']
def tr_for(layer,angle,cx,cy):
    def tr(lx,ly):
        x=lx/MIL; y=ly/MIL; th=int(round(angle))%360
        if layer==2:
            if th==0: du,dv=y,-x
            elif th==90: du,dv=-x,-y
            elif th==180: du,dv=-y,x
            else: du,dv=x,y
        else:
            if th==0: du,dv=-y,-x
            elif th==90: du,dv=-x,y
            elif th==180: du,dv=y,x
            else: du,dv=x,-y
        return cx+du, cy+dv
    return tr
boxes={}; ctr={}
for cid,c in comps.items():
    ref=attrs.get(cid,{}).get('Designator'); fp=attrs.get(cid,{}).get('Footprint')
    if not ref or fp not in fps: continue
    th=int(round(c['angle']))%360; lay=c['layerId']
    cu=-c['y']/MIL; cv=36.1-(c['x']-500)/MIL
    ctr[ref]=(cu,cv,lay,th)
    tr=tr_for(lay,th,cu,cv)
    xs=[];ys=[]
    for h,b in fps[fp]:
        ty=h.get('type'); lid=(b or {}).get('layerId') if isinstance(b,dict) else None
        if ty=='PAD' and b:
            dp=b.get('defaultPad') or {}
            w=(dp.get('width') or 0)/2; hh=(dp.get('height') or 0)/2
            if w==0: w=hh=20
            x=b.get('centerX',0);y=b.get('centerY',0)
            for dx,dy in [(-w,-hh),(w,hh)]:
                u,v=tr(x+dx,y+dy); xs.append(u);ys.append(v)
        elif ty in ('POLY','FILL') and b and lid in (3,4,48,49,50):
            path=b.get('path',[]); subs=path if path and isinstance(path[0],list) else [path]
            for sub in subs:
                if not sub: continue
                i=0
                while i<len(sub):
                    tok=sub[i]
                    if isinstance(tok,str): i+=1; continue
                    if i+1<len(sub) and isinstance(sub[i+1],(int,float)):
                        u,v=tr(sub[i],sub[i+1]); xs.append(u);ys.append(v); i+=2
                    else: i+=1
    if xs: boxes[ref]=(min(xs),max(xs),min(ys),max(ys))
def dbox(a,b):
    dx=max(a[0]-b[1],b[0]-a[1],0); dy=max(a[2]-b[3],b[2]-a[3],0); return math.hypot(dx,dy)
print('== key boxes (u0,u1,v0,v1):')
for r in ['J2','U5','J4','U8','U1','J5','J3','U11','U13','C37','C38','U12','L2','U3','U4','J1','SW1','U7','C30','R12','R13','C31','R31','R40']:
    if r in boxes:
        b=boxes[r]; print('%-4s u[%.2f,%.2f] v[%.2f,%.2f] ctr(%.2f,%.2f) L%d'%(r,b[0],b[1],b[2],b[3],ctr[r][0],ctr[r][1],ctr[r][2]))
print('== gaps:')
for a,b in [('J2','U5'),('J4','U8'),('U1','J5'),('U5','U1'),('U1','U8'),('J5','J3'),('J5','J1'),('J3','SW1'),('U13','U5'),('U13','U1'),('U13','U12'),('U13','L2'),('U13','U3'),('U13','U4')]:
    if a in boxes and b in boxes: print('  %s-%s: %.2f mm'%(a,b,dbox(boxes[a],boxes[b])))
# screen rect from U11 box
sb=boxes['U11']; print('U11 silk/pad box',tuple(round(x,2) for x in sb))
# screen real: U11 silk only? use box as screen footprint approx
D=json.loads(json.load(open('dump_R9_final2.json',encoding='utf-8'))['value'])
print('== B-side comps whose body box intersects U11 box:')
for r,b in boxes.items():
    if ctr[r][2]==2 and r!='U11':
        if b[1]>sb[0] and b[0]<sb[1] and b[3]>sb[2] and b[2]<sb[3]:
            print('  ',r,tuple(round(x,2) for x in b),'ctr',(round(ctr[r][0],2),round(ctr[r][1],2)))
print('== B-side comps within 1.2mm outside U11 box:')
for r,b in boxes.items():
    if ctr[r][2]==2 and r!='U11':
        if dbox(b,sb)<1.2: print('  ',r,'gap %.2f'%dbox(b,sb),tuple(round(x,2) for x in b))
# pads inside screen box (B side), any comp except U11
print('== B-side pads inside U11 box (except U11):')
inb=collections.Counter()
for p_ in D['pads']:
    if p_['ref']=='U11': continue
    if ctr.get(p_['ref'],(0,0,1,0))[2]!=2: continue
    if sb[0]<p_['u']<sb[1] and sb[2]<p_['v']<sb[3]: inb[p_['ref']]+=1
print(dict(inb))
