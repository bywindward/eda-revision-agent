# -*- coding: utf-8 -*-
import json, math

C=json.loads(json.load(open('copper_reset.json',encoding='utf-8'))['value'])
holes=json.load(open('holes_dsn.json'))  # [ref,hu,hv,dx,dy,rr,rho]
comp_face={c[0]:c[4] for c in C['comps']}   # 1=F,2=B
THT={'J6'}
MIL=0.0254

def pad_extents(p):
    pd=p['pad']; rot=float(p.get('rot') or 0)%180
    if len(pd)<3 or not isinstance(pd[1],(int,float)): return (0.6,0.6)
    a,b=pd[1]*MIL,pd[2]*MIL
    if abs(rot-90)<1: return (a,b)
    return (b,a)

# build obstacles per layer: list of (kind, net, geom, label)
OBS={l:[] for l in (1,2,15,16,17,18)}
for p in C['pads']:
    eu,ev=pad_extents(p)
    face=comp_face.get(p['ref'],1)
    lays=[1,2,15,16,17,18] if p['ref'] in THT else [face]
    onet=p['net'] if p['net'] else '__NC__'
    for l in lays:
        OBS[l].append(('rect',onet,(p['u']-eu/2,p['v']-ev/2,p['u']+eu/2,p['v']+ev/2),'%s.%s'%(p['ref'],p['num'])))
for t in C['lines']:
    l=t['lay']
    if l in OBS:
        OBS[l].append(('seg',t['net'],(t['u1'],t['v1'],t['u2'],t['v2'],t['w']*MIL),'L:'+t['id'][-6:]))
for v in C['vias']:
    r=v['d']/2*MIL
    for l in OBS:
        OBS[l].append(('circ',v['net'],(v['u'],v['v'],r),'V:'+v['id'][-6:]))
HOLES=[(h[1],h[2],h[6]) for h in holes]  # actual hole radius mm (rho)

def pt_seg(px,py,x1,y1,x2,y2):
    dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
    if L==0: return math.hypot(px-x1,py-y1)
    t=max(0,min(1,((px-x1)*dx+(py-y1)*dy)/L))
    return math.hypot(px-(x1+t*dx),py-(y1+t*dy))
def seg_seg(a,b):
    x1,y1,x2,y2=a; x3,y3,x4,y4=b
    def ccw(ax,ay,bx,by,cx,cy): return (ax-cx)*(by-cy)-(ay-cy)*(bx-cx)
    d1=ccw(x3,y3,x4,y4,x1,y1); d2=ccw(x3,y3,x4,y4,x2,y2); d3=ccw(x1,y1,x2,y2,x3,y3); d4=ccw(x1,y1,x2,y2,x4,y4)
    if ((d1>0)!=(d2>0)) and ((d3>0)!=(d4>0)): return 0.0
    return min(pt_seg(x1,y1,x3,y3,x4,y4),pt_seg(x2,y2,x3,y3,x4,y4),pt_seg(x3,y3,x1,y1,x2,y2),pt_seg(x4,y4,x1,y1,x2,y2))
def pt_rect(px,py,r):
    dx=max(r[0]-px,0,px-r[2]); dy=max(r[1]-py,0,py-r[3]); return math.hypot(dx,dy)
def seg_rect(x1,y1,x2,y2,r):
    # distance segment to axis-aligned rect
    if (r[0]<=x1<=r[2] and r[1]<=y1<=r[3]) or (r[0]<=x2<=r[2] and r[1]<=y2<=r[3]): return 0.0
    edges=[(r[0],r[1],r[2],r[1]),(r[2],r[1],r[2],r[3]),(r[2],r[3],r[0],r[3]),(r[0],r[3],r[0],r[1])]
    return min(seg_seg((x1,y1,x2,y2),e) for e in edges)

def check_seg(net,layer,u1,v1,u2,v2,w_mil=10.0,clear=0.10,ignore=(),verbose=False):
    """return (min_gap, [(gap,label,net)]) ; ignores same-net obstacles. ignore: line id endings."""
    hw=w_mil*MIL/2; worst=1e9; blocks=[]
    # holes (all nets)
    for (hx,hy,hr) in HOLES:
        g=pt_seg(hx,hy,u1,v1,u2,v2)-hr-hw
        if g<worst: worst=g
        if g<clear: blocks.append((round(g,3),'HOLE',(round(hx,2),round(hy,2))))
    for kind,on,geom,lab in OBS.get(layer,[]):
        if on==net: continue
        if any(lab.endswith(ig) for ig in ignore): continue
        if kind=='seg':
            x3,y3,x4,y4,ow=geom
            g=seg_seg((u1,v1,u2,v2),(x3,y3,x4,y4))-hw-ow/2
        elif kind=='circ':
            cx,cy,r=geom; g=pt_seg(cx,cy,u1,v1,u2,v2)-hw-r
        else:
            g=seg_rect(u1,v1,u2,v2,geom)-hw
        if g<worst: worst=g
        if g<clear: blocks.append((round(g,3),lab,on))
    blocks.sort()
    return worst, blocks

def check_via(net,u,v,d_mil=23.622,clear=0.10,ignore=()):
    r=d_mil*MIL/2; worst=1e9; blocks=[]
    for (hx,hy,hr) in HOLES:
        g=math.hypot(u-hx,v-hy)-r-hr
        if g<worst: worst=g
        if g<clear: blocks.append((round(g,3),'HOLE',(round(hx,2),round(hy,2))))
    for layer in OBS:
        for kind,on,geom,lab in OBS[layer]:
            if on==net: continue
            if any(lab.endswith(ig) for ig in ignore): continue
            if kind=='seg':
                x3,y3,x4,y4,ow=geom; g=pt_seg(u,v,x3,y3,x4,y4)-r-ow/2
            elif kind=='circ':
                cx,cy,rr=geom; g=math.hypot(u-cx,v-cy)-r-rr
            else:
                g=pt_rect(u,v,geom)-r
            if g<worst: worst=g
            if g<clear: blocks.append((round(g,3),lab,on))
    blocks.sort()
    return worst, blocks

def pad_at(ref,num):
    for p in C['pads']:
        if p['ref']==ref and p['num']==str(num): return p
    return None

if __name__=='__main__':
    for ref,num in [('U11','10'),('U11','12'),('C13','1'),('L1','1'),('L1','2'),('J2','2'),('C14','1'),('C14','2'),('U5','11'),('U5','3'),('R37','1'),('U1','4'),('J5','7'),('U1','21'),('TP9','1'),('U8','60'),('TP8','1'),('U8','59')]:
        p=pad_at(ref,num)
        if p: print(ref,num,p['net'],'u,v=',round(p['u'],3),round(p['v'],3),'ext',tuple(round(x,2) for x in pad_extents(p)),'face',comp_face.get(ref))
        else: print(ref,num,'NOT FOUND')
