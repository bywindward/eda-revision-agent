# -*- coding: utf-8 -*-
import sys,json,math,traceback
sys.path.insert(0,'.')
import planner as P, astar_eda as A
C=P.C
A.LIDX={l:i for i,l in enumerate(A.LAYERS)}
A.IGNORE={'ba4fb1','7ff78e','7b0ebc'}
PADS={(p['ref'],p['num']):p for p in C['pads']}
def pad(r,n): return PADS[(r,str(n))]
# ---------- 1) routes by A* (sequential) ----------
extra=[]
def add_extra(net,segs,vias,w=10):
    for (lay,u1,v1,u2,v2) in segs:
        if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
        for L in (1,2,15,16,17,18): continue
        extra.append((lay,'seg',net,(u1,v1,u2,v2,w*P.MIL),'virt'))
    for (l1,vv,l2) in vias:
        for lay in (1,2,15,16,17,18):
            extra.append((lay,'circ',net,(vv[0],vv[1],23.622*P.MIL/2),'virt'))
routes=[]
rfin={'net':'GNSS_RF_IN','w':12,'segs':[(1,68.42,5.1,67.70,4.85),(1,67.70,4.85,66.6,4.6)],'vias':[]}
add_extra('GNSS_RF_IN',rfin['segs'],[],12); routes.append(rfin)
tests=[('GNSS_ANT',('J2','2'),('C14','1'),1,30,6,12),('GNSS_ANT',('C14','1'),('L1','2'),1,30,6,12),('VCC_RF',('L1','1'),('C13','1'),1,30,6,12),('VCC_RF',('C13','1'),('U5','9'),1,30,6,12),('GNSS_1PPS',('U5','3'),('R37','1'),None,14,1.5,10),('GNSS_1PPS',('R37','1'),('U1','4'),None,14,1.5,10),('SD_MISO',('J5','7'),('U1','21'),None,14,1.5,10),('3V3',('U11','10'),('C11','1'),2,20,3,10),('3V3',('U11','12'),('C25','1'),2,20,3,10)]
for net,a,b,pref,vc,pc,w in tests:
    res=A.connect(net,pad(*a),pad(*b),prefer_layer=pref,via_cost=vc,prefer_cost=pc,extra=extra)
    if not res: print('NO PATH',net,a,b); continue
    print('%-10s %-20s segs %d vias %d L%s'%(net,str(a)+'->'+str(b),len(res['segs']),len(res['vias']),sorted(set(s[0] for s in res['segs']))))
    add_extra(net,res['segs'],res['vias'],w)
    routes.append({'net':net,'w':w,'segs':res['segs'],'vias':res['vias']})
# narrow USB test point routes
A.HW=6*P.MIL/2; A.CLEAR=0.105
dp=A.connect('USB_MOD_DP',pad('U8','59'),pad('TP8','1'),prefer_layer=1,via_cost=30,prefer_cost=10)
print('DP',None if not dp else (len(dp['segs']),len(dp['vias'])))
routes.append({'net':'USB_MOD_DP','w':6,'segs':dp['segs'],'vias':dp['vias']})
ex_dp=list(extra)+[(l,'seg','USB_MOD_DP',(u1,v1,u2,v2,6*P.MIL),'virt') for (l,u1,v1,u2,v2) in dp['segs'] if abs(u1-u2)>0.01 or abs(v1-v2)>0.01]
dm=A.connect('USB_MOD_DM',pad('U8','60'),pad('TP9','1'),prefer_layer=1,via_cost=30,prefer_cost=10,extra=ex_dp)
print('DM',None if not dm else (len(dm['segs']),len(dm['vias'])))
routes.append({'net':'USB_MOD_DM','w':6,'segs':dm['segs'],'vias':dm['vias']})
# ---------- 2) manual edits ----------
def find_line(net,lay,p1,p2,tol=0.04):
    for t in C['lines']:
        if t['net']!=net or t['lay']!=lay: continue
        if (math.hypot(t['u1']-p1[0],t['v1']-p1[1])<tol and math.hypot(t['u2']-p2[0],t['v2']-p2[1])<tol) or (math.hypot(t['u2']-p1[0],t['v2']-p1[1])<tol and math.hypot(t['u1']-p2[0],t['v1']-p2[1])<tol):
            return t['id']
    return None
def find_via(net,u,v,tol=0.04):
    for w in C['vias']:
        if w['net']==net and math.hypot(w['u']-u,w['v']-v)<tol: return w['id']
    return None
dels=[]; missing=[]
def D(tag,id):
    if id: dels.append(id)
    else: missing.append(tag)
for p1,p2 in [((32.77,28.45),(32.77,29.43)),((31.68,29.37),(31.74,29.43)),((31.74,29.43),(32.77,29.43)),((40.26,29.43),(39.22,29.43)),((39.22,28.45),(39.22,29.43))]:
    D(('gnd',p1),find_line('GND',1,p1,p2))
D('key2a',find_line('KEY2',15,(33.03,28.24),(33.03,30.31)))
D('key2b',find_line('KEY2',15,(33.03,30.31),(35.04,32.32)))
D('simclk',find_line('SIM_CLK',15,(13.41,24.95),(10.9,27.46)))
D('vbus15',find_line('VBUS',15,(33.64,30.16),(33.64,29.85)))
D('vbus17',find_line('VBUS',17,(32.41,31.39),(33.64,30.16)))
D('vbus1',find_line('VBUS',1,(33.64,30.16),(33.64,30.04)))
D('vbusvia',find_via('VBUS',33.64,30.16))
D('umv_long',find_line('USB_MOD_VBUS',17,(45.94,31.98),(67.76,31.98)))
D('pwrA',find_line('PWR_EN',2,(14.54,10.35),(14.54,9.35)))
D('pwrB',find_line('PWR_EN',2,(14.54,9.35),(15.02,8.87)))
for p1,p2 in [((15.96,9.91),(16.59,9.28)),((16.59,9.28),(16.59,8.54)),((16.59,8.54),(17.9,7.23))]: D(('v3',p1),find_line('3V3',2,p1,p2))
for p1,p2 in [((18.61,5.98),(18.61,7.78)),((18.61,7.78),(18.56,7.83)),((18.56,7.83),(18.56,8.11)),((18.56,8.11),(17.9,8.77)),((18.61,5.98),(17.9,5.98))]: D(('gndc',p1),find_line('GND',2,p1,p2))
print('deletes',len(dels),'missing',missing)
adds_lines=[]; adds_vias=[]
def L(net,lay,pts,w=10):
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        if abs(a[0]-b[0])<1e-6 and abs(a[1]-b[1])<1e-6: continue
        adds_lines.append({'net':net,'lay':lay,'u1':round(a[0],2),'v1':round(a[1],2),'u2':round(b[0],2),'v2':round(b[1],2),'w':w})
def V(net,u,v): adds_vias.append({'net':net,'u':round(u,2),'v':round(v,2),'d':23.622,'h':11.811})
L('PWR_EN',2,[(16.05,8.71),(17.15,8.71),(17.15,5.2),(20.65,5.25),(20.65,5.5),(20.9,5.5),(20.9,5.75),(21.15,5.75),(21.15,10.25),(20.9,10.25),(20.9,10.75),(19.15,10.75),(19.15,13.0),(18.9,13.0),(18.9,13.25),(17.15,13.25),(17.2,13.1)])
L('3V3',2,[(17.9,7.23),(17.9,8.0),(19.2,8.0),(19.2,10.02),(17.9,10.02)])
L('KEY2',15,[(33.03,28.24),(32.40,28.50),(32.40,30.31),(35.04,32.32)])
L('SIM_CLK',15,[(13.41,24.95),(13.40,26.50),(10.90,26.50),(10.90,27.46)])
V('VBUS',33.60,30.50)
L('VBUS',15,[(33.60,30.50),(33.64,29.85)])
L('VBUS',17,[(32.41,31.39),(33.60,30.50)])
L('VBUS',1,[(33.60,30.50),(33.64,30.04)])
L('USB_MOD_VBUS',17,[(45.94,31.98),(60.90,31.98),(61.60,30.95),(66.40,30.95),(67.20,31.98),(67.76,31.98)])
L('PWR_EN',18,[(63.41,32.66),(61.40,33.10),(61.30,31.00),(62.02,31.27)])
for r in routes:
    net=r['net']; w=r['w']
    for (lay,u1,v1,u2,v2) in r['segs']:
        if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
        L(net,lay,[(u1,v1),(u2,v2)],w)
    for (l1,vv,l2) in r['vias']:
        V(net,vv[0],vv[1])
# ---------- 3) unified validation ----------
DEL=set(dels)
O={l:[] for l in (1,2,15,16,17,18)}
for l in O:
    for t in C['lines']:
        if t['lay']==l and t['id'] not in DEL:
            O[l].append(('seg',t['net'],(t['u1'],t['v1'],t['u2'],t['v2'],t['w']*P.MIL),'L:'+t['id'][-6:]))
    for v in C['vias']:
        if v['id'] not in DEL:
            O[l].append(('circ',v['net'],(v['u'],v['v'],v['d']/2*P.MIL),'V:'+v['id'][-6:]))
    for p in C['pads']:
        eu,ev=P.pad_extents(p); face=P.comp_face.get(p['ref'],1)
        onet=p['net'] if p['net'] else '__NC__'
        if p['ref'] in P.THT or face==l:
            O[l].append(('rect',onet,(p['u']-eu/2,p['v']-ev/2,p['u']+eu/2,p['v']+ev/2),'%s.%s'%(p['ref'],p['num'])))
HO=list(P.HOLES)
def seg_gap(net,lay,u1,v1,u2,v2,w):
    hw=w*P.MIL/2; worst=1e9; blk=[]
    for hx,hy,hr in HO:
        g=P.pt_seg(hx,hy,u1,v1,u2,v2)-hr-hw
        if g<worst: worst=g
        if g<0.0999: blk.append(('hole',round(g,3)))
    for kind,on,geom,lab in O[lay]:
        if on==net: continue
        if kind=='seg': x3,y3,x4,y4,ow=geom; g=P.seg_seg((u1,v1,u2,v2),(x3,y3,x4,y4))-hw-ow/2
        elif kind=='circ': cx,cy,r=geom; g=P.pt_seg(cx,cy,u1,v1,u2,v2)-hw-r
        else: g=P.seg_rect(u1,v1,u2,v2,geom)-hw
        if g is None: continue
        if g<worst: worst=g
        if g<0.0999: blk.append((lab,on,round(g,3)))
    return worst,blk
def via_gap(net,u,v,d=23.622):
    r=d*P.MIL/2; worst=1e9; blk=[]
    for hx,hy,hr in HO:
        g=math.hypot(u-hx,v-hy)-r-hr
        if g<worst: worst=g
        if g<0.0999: blk.append(('hole',round(g,3)))
    for l in O:
        for kind,on,geom,lab in O[l]:
            if on==net: continue
            if kind=='seg': x3,y3,x4,y4,ow=geom; g=P.pt_seg(u,v,x3,y3,x4,y4)-r-ow/2
            elif kind=='circ': cx,cy,rr=geom; g=math.hypot(u-cx,v-cy)-r-rr
            else: g=P.pt_rect(u,v,geom)-r
            if g<worst: worst=g
            if g<0.0999: blk.append((lab,on,l,round(g,3)))
    return worst,blk
try:
    fails=0
    for i,a in enumerate(adds_lines):
        g,blk=seg_gap(a['net'],a['lay'],a['u1'],a['v1'],a['u2'],a['v2'],a['w'])
        for j,b in enumerate(adds_lines):
            if i==j or b['net']==a['net'] or b['lay']!=a['lay']: continue
            if a['lay'] not in (1,2,15,16,17,18): continue
            hw=(a['w']+b['w'])*P.MIL/2
            gg=P.seg_seg((a['u1'],a['v1'],a['u2'],a['v2']),(b['u1'],b['v1'],b['u2'],b['v2']))-hw
            if gg<g: g=gg; blk=[('ADD:'+b['net'],round(gg,3))]
        for b in adds_vias:
            if b['net']==a['net']: continue
            gg=P.pt_seg(b['u'],b['v'],a['u1'],a['v1'],a['u2'],a['v2'])-a['w']*P.MIL/2-b['d']*P.MIL/2
            if gg<g: g=gg; blk=[('ADDVIA:'+b['net'],round(gg,3))]
        if g<0.0999:
            fails+=1; print(' FAIL SEG',a,'gap',round(g,4),blk[:4])
    for i,b in enumerate(adds_vias):
        g,blk=via_gap(b['net'],b['u'],b['v'],b['d'])
        for j,b2 in enumerate(adds_vias):
            if i==j or b2['net']==b['net']: continue
            gg=math.hypot(b['u']-b2['u'],b['v']-b2['v'])-(b['d']+b2['d'])*P.MIL/2
            if gg<g: g=gg; blk=[('ADDVIA:'+b2['net'],round(gg,3))]
        if g<0.0999: fails+=1; print(' FAIL VIA',b,'gap',round(g,4),blk[:4])
    print('adds lines',len(adds_lines),'vias',len(adds_vias),'fails',fails)
    json.dump({'dels':dels,'lines':adds_lines,'vias':adds_vias},open('final_edits.json','w'))
except Exception as e:
    traceback.print_exc()
