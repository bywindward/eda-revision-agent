# -*- coding: utf-8 -*-
import json, math
from collections import defaultdict

BOARD_W = 36.1
BOARD_L = 72.0

PLACE = {
 # ref: (face 'F'/'B', u, v, rl)
 # ---------- F side (module face) ----------
 'U8':('F',11.5,11.9,270), 'J4':('F',3.4,2.0,270), 'C24':('F',5.7,3.4,0),
 'C18':('F',4.6,21.0,0),
 'R45':('F',8.8,2.2,0), 'R46':('F',10.6,2.2,0), 'R47':('F',12.4,2.2,0), 'R48':('F',14.2,2.2,0),
 'C22':('F',17.2,2.2,0), 'R26':('F',20.5,2.2,0),
 'U1':('F',33.0,11.1,0),
 'U5':('F',60.5,10.5,0), 'J2':('F',70.4,8.0,0), 'C14':('F',68.9,5.1,0),
 'L1':('F',69.5,10.9,180), 'C13':('F',69.0,12.6,180),
 'C15':('F',51.5,14.8,90), 'C16':('F',49.8,14.8,90), 'FB1':('F',48.0,14.8,90),
 'R14':('F',51.5,10.5,90), 'R15':('F',49.8,10.5,90),
 'D4':('F',43.3,18.0,90), 'R9':('F',49.7,17.4,90), 'U4':('F',47.5,18.3,0),
 'R51':('F',46.8,3.0,0), 'R52':('F',48.6,3.0,0),
 'R19':('F',46.5,5.6,0), 'R20':('F',48.4,5.6,0), 'C17':('F',47.4,7.4,90), 'R33':('F',50.2,6.2,90),
 'C23':('F',43.9,3.9,90), 'R10':('F',43.9,6.3,90), 'C8':('F',43.9,8.8,90), 'R11':('F',43.9,11.5,90),
 'J5':('F',60.2,26.9,90), 'J1':('F',36.0,31.0,180), 'J3':('F',16.0,30.0,90),
 'BT1':('F',2.4,33.6,270), 'BT2':('F',2.4,28.0,270),
 'TP8':('F',1.5,5.5,0), 'TP9':('F',1.5,7.8,0), 'TP10':('F',70.2,33.5,0),
 'U9':('F',24.8,24.2,270), 'C6':('F',27.6,23.4,0), 'C12':('F',21.6,21.0,0),
 'U13':('B',13.5,22.0,90), 'C38':('B',16.4,20.8,0),
 'U12':('B',6.5,22.0,270), 'C37':('B',9.4,20.6,0), 'C35':('B',9.4,22.0,0), 'C36':('B',9.4,23.4,0),
 'C32':('F',30.0,24.0,90),
 # ---------- B side (screen face) ----------
 'U11':('B',36.0,10.0,0),
 'SW2':('B',26.0,30.0,90), 'SW3':('B',36.0,30.0,90), 'SW4':('B',46.0,30.0,90),
 'C26':('B',21.0,28.2,90), 'R29':('B',22.7,28.2,90),
 'C27':('B',31.2,28.2,90), 'R30':('B',33.0,28.2,90),
 'C28':('B',41.2,28.2,90), 'R31':('B',43.0,28.2,90),
 'LED1':('B',21.5,20.1,90), 'LED2':('B',24.5,20.1,90), 'LED3':('B',27.5,20.1,90),
 'LED4':('B',31.4,20.1,0), 'C39':('B',34.2,20.1,0),
 'R8':('B',20.8,22.0,0), 'R16':('B',22.9,22.0,0), 'R17':('B',25.0,22.0,0), 'R38':('B',27.1,22.0,0),
 'R39':('B',29.2,22.0,0), 'R34':('B',31.3,22.0,0), 'R35':('B',33.4,22.0,0), 'R36':('B',35.5,22.0,0), 'R37':('B',37.6,22.0,0),
 'Q6':('B',22.0,24.1,0), 'Q4':('B',25.2,24.1,0), 'Q5':('B',28.4,24.1,0),
 'Q3':('B',39.6,18.0,0), 'R27':('B',42.0,17.8,0), 'R28':('B',44.1,17.8,0), 'R32':('B',46.2,17.8,0),
 'R23':('B',50.6,20.5,90),
 'J6':('B',1.27,18.4,90), 'SW1':('B',64.0,34.0,180),
 'U3':('B',14.0,7.0,270), 'L2':('B',6.5,15.8,0),
 'C1':('B',10.0,5.3,90), 'C2':('B',10.0,7.9,90), 'C33':('B',10.0,10.5,90),
 'C4':('B',17.9,5.2,90), 'C5':('B',17.9,8.0,90), 'C29':('B',17.9,10.8,90),
 'R6':('B',10.5,12.6,0), 'R7':('B',12.4,12.6,0), 'C34':('B',14.9,12.6,0), 'R5':('B',17.2,12.6,0),
 'F1':('B',54.0,3.8,0), 'D1':('B',60.0,3.8,0), 'U7':('B',52.0,8.0,0), 'R4':('B',54.9,6.5,90),
 'C30':('B',48.9,11.6,90), 'C31':('B',53.9,11.0,90), 'Q1':('B',58.5,8.6,0),
 'R1':('B',61.3,7.4,90), 'R2':('B',62.9,7.4,90), 'R3':('B',60.9,10.3,90),
 'R12':('B',50.5,13.6,0), 'R13':('B',52.6,13.6,0), 'R40':('B',55.6,12.6,0),
 'C19':('B',50.4,17.0,90), 'C20':('B',52.7,17.0,90), 'C21':('B',55.0,17.0,90),
 'C9':('B',38.3,6.0,90), 'C10':('B',38.3,8.7,90), 'C11':('B',38.3,11.4,90), 'C25':('B',38.3,14.1,90),
 'TP1':('B',24.5,35.0,0), 'TP2':('B',26.5,35.0,0), 'TP3':('B',28.5,35.0,0), 'TP4':('B',30.5,35.0,0),
 'TP5':('B',32.5,35.0,0), 'TP6':('B',34.5,35.0,0), 'TP7':('B',36.5,35.0,0),
}

def rot(x,y,deg):
    t=math.radians(deg); c,s=math.cos(t),math.sin(t)
    return (x*c+y*s, -x*s+y*c)

def load_state(fn):
    v=json.loads(json.load(open(fn,encoding='utf-8'))['value'])
    if isinstance(v,str): v=json.loads(v)
    pads=defaultdict(list)
    for p in v['pads']: pads[p['ref']].append(p)
    comps={}
    for c in v['comps']:
        x=(c[1]-500)/39.3701; y=-c[2]/39.3701
        comps[c[0]]=dict(x=x,y=y,rb=c[3],face='F' if c[4]==1 else 'B',fp=c[5],pad_pose=c, pid=None)
    return comps,pads

def local_pads(comp, pads):
    # local in landscape comp frame at its current rl
    u=comp['y']; vv=BOARD_W-comp['x']; rl=(comp['rb']-90)%360
    out={}
    for p in pads:
        pu=p['y']; pv=BOARD_W-p['x']
        du,dv=pu-u,pv-vv
        l=rot(du,dv,-rl)
        out[str(p['num'])]=dict(lx=l[0],ly=l[1],pad=p.get('pad'),rot=p.get('rot'),net=p.get('net'),rl_old=rl,w=p.get('pad',[None,0,0])[1]*0.0254 if len(p.get('pad',[]))>2 and isinstance(p['pad'][1],(int,float)) else 0,h=p.get('pad',[None,0,0])[2]*0.0254 if len(p.get('pad',[]))>2 and isinstance(p['pad'][2],(int,float)) else 0)
    return out

if __name__=='__main__':
    comps,pads=load_state('state_relayout_after_sch.json')
    print('comps',len(comps),'placed',len(PLACE))
    miss=[r for r in comps if r not in PLACE]; extra=[r for r in PLACE if r not in comps]
    print('missing placement:',miss); print('extra placement:',extra)
    # compute target pad boxes per face
    boxes=[]  # (face,ref,num,cx,cy,hw,hh,net)
    occ=[]
    for ref,(face,u,v,rl) in PLACE.items():
        if ref not in comps: continue
        lp=local_pads(comps[ref],pads[ref])
        for num,pp in lp.items():
            dx,dy=rot(pp['lx'],pp['ly'],rl)
            cx,cy=u+dx,v+dy
            pd=pp['pad'] or ['RECT',0,0]
            w,h=pp['w'],pp['h']
            ang=((pp['rot'] or 0) + (rl - pp['rl_old'])) % 180
            if pd[0]=='POLYGON':
                w=h=max(w,h,1.25)
                ang=0
            pw,ph=(w,h) if (ang<45 or ang>135) else (h,w)
            boxes.append((face,ref,num,cx,cy,pw,ph,ang,pp['net']))
    # overlap check: gap between axis-aligned approx boxes (with rotation ignored except 90 swaps already in w/h from state? pads stored world at old pose!)
    # NOTE pp w/h already in world orientation at old pose; after rl change, pad orientation rotates; approximate via rect with ang
    bad=[]
    for i in range(len(boxes)):
        fa,ra,na,ax,ay,aw,ah,aa,net_a=boxes[i]
        for j in range(i+1,len(boxes)):
            fb,rb,nb,bx,by,bw,bh,ab,net_b=boxes[j]
            if fa!=fb: continue
            if ra==rb: continue
            # axis-aligned check using half extents already oriented? approximate: use max extents
            hwa,hha=(aw/2,ah/2)
            hwb,hbb=(bw/2,bh/2)
            gap=math.hypot(max(abs(ax-bx)-hwa-hwb,0), max(abs(ay-by)-hha-hbb,0))
            if gap < 0.08:
                bad.append((round(gap,3),fa,ra,na,round(ax,2),round(ay,2),rb,nb,round(bx,2),round(by,2),net_a,net_b))
    bad.sort()
    print('potential overlaps(closest first) total',len(bad))
    for b in bad[:60]: print(' ',b)
    # bounds check
    outb=[]
    for face,ref,num,cx,cy,pw,ph,ang,net in boxes:
        if cx-pw/2< -0.05 or cx+pw/2>BOARD_L+0.05 or cy-ph/2< -0.05 or cy+ph/2>BOARD_W+0.05:
            outb.append((face,ref,num,round(cx,2),round(cy,2),round(pw,2),round(ph,2)))
    print('out of board pads:',len(outb))
    for b in outb[:20]: print('  ',b)
    json.dump({r:list(PLACE[r]) for r in PLACE},open('place_targets.json','w'),indent=0)
