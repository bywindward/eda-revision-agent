# -*- coding: utf-8 -*-
import sys,json,math,traceback
sys.path.insert(0,'.')
import planner as P
C=P.C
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
    D(('gnd',p1,p2),find_line('GND',1,p1,p2))
D('key2a',find_line('KEY2',15,(33.03,28.24),(33.03,30.31)))
D('key2b',find_line('KEY2',15,(33.03,30.31),(35.04,32.32)))
D('simclk',find_line('SIM_CLK',15,(13.41,24.95),(10.9,27.46)))
D('vbus15',find_line('VBUS',15,(33.64,30.16),(33.64,29.85)))
D('vbus17',find_line('VBUS',17,(32.41,31.39),(33.64,30.16)))
D('vbus1',find_line('VBUS',1,(33.64,30.16),(33.64,30.04)))
D('vbusvia',find_via('VBUS',33.64,30.16))
D('umv_via',find_via('USB_MOD_VBUS',15.08,9.57))
D('umv_f',find_line('USB_MOD_VBUS',1,(15.08,8.08),(15.08,9.57)))
D('umv_17',find_line('USB_MOD_VBUS',17,(15.08,9.57),(15.28,9.37)))
D('umv_long',find_line('USB_MOD_VBUS',17,(45.94,31.98),(67.76,31.98)))
for p1,p2 in [((14.54,10.35),(14.54,9.35)),((14.54,9.35),(15.02,8.87)),((15.02,8.87),(15.90,8.87)),((15.90,8.87),(16.05,8.71)),((16.05,8.71),(16.05,7.5)),((15.45,7.5),(16.05,7.5))]:
    D(('pwr',p1,p2),find_line('PWR_EN',2,p1,p2))
print('deletes',len(dels),'missing',missing)
adds_lines=[]; adds_vias=[]
def L(net,lay,pts,w=10):
    for i in range(len(pts)-1):
        a,b=pts[i],pts[i+1]
        if abs(a[0]-b[0])<1e-6 and abs(a[1]-b[1])<1e-6: continue
        adds_lines.append({'net':net,'lay':lay,'u1':round(a[0],2),'v1':round(a[1],2),'u2':round(b[0],2),'v2':round(b[1],2),'w':w})
def V(net,u,v,d=23.622,h=11.811): adds_vias.append({'net':net,'u':round(u,2),'v':round(v,2),'d':d,'h':h})
L('PWR_EN',2,[(14.54,10.35),(15.02,10.35),(15.02,8.87),(15.90,8.87)])
V('USB_MOD_VBUS',15.4,10.8)
L('USB_MOD_VBUS',1,[(15.08,8.08),(15.4,8.08),(15.4,10.8)])
L('USB_MOD_VBUS',17,[(15.4,10.8),(15.28,10.8),(15.28,9.37)])
L('KEY2',15,[(33.03,28.24),(32.40,28.50),(32.40,30.31),(35.04,32.32)])
L('SIM_CLK',15,[(13.41,24.95),(13.40,26.50),(10.90,26.50),(10.90,27.46)])
V('VBUS',33.60,30.50)
L('VBUS',15,[(33.60,30.50),(33.64,29.85)])
L('VBUS',17,[(32.41,31.39),(33.60,30.50)])
L('VBUS',1,[(33.60,30.50),(33.64,30.04)])
L('USB_MOD_VBUS',17,[(45.94,31.98),(60.90,31.98),(61.60,30.95),(66.40,30.95),(67.20,31.98),(67.76,31.98)])
L('PWR_EN',18,[(63.41,32.66),(61.40,33.10),(61.30,31.00),(62.02,31.27)])
art=json.load(open('astar_routes.json'))
for r in art:
    net=r['net']; w=r['w']
    for (lay,u1,v1,u2,v2) in r['segs']:
        if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
        L(net,lay,[(u1,v1),(u2,v2)],w)
    for (l1,vv,l2) in r['vias']:
        V(net,vv[0],vv[1])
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
        if g<0.1: blk.append(('hole',round(g,3)))
    for kind,on,geom,lab in O[lay]:
        if on==net: continue
        if kind=='seg':
            x3,y3,x4,y4,ow=geom; g=P.seg_seg((u1,v1,u2,v2),(x3,y3,x4,y4))-hw-ow/2
        elif kind=='circ':
            cx,cy,r=geom; g=P.pt_seg(cx,cy,u1,v1,u2,v2)-hw-r
        else:
            g=P.seg_rect(u1,v1,u2,v2,geom)-hw
        if g is None: continue
        if g<worst: worst=g
        if g<0.1: blk.append((lab,on,round(g,3)))
    return worst,blk
def via_gap(net,u,v,d=23.622):
    r=d*P.MIL/2; worst=1e9; blk=[]
    for hx,hy,hr in HO:
        g=math.hypot(u-hx,v-hy)-r-hr
        if g<worst: worst=g
        if g<0.1: blk.append(('hole',round(g,3)))
    for l in O:
        for kind,on,geom,lab in O[l]:
            if on==net: continue
            if kind=='seg':
                x3,y3,x4,y4,ow=geom; g=P.pt_seg(u,v,x3,y3,x4,y4)-r-ow/2
            elif kind=='circ':
                cx,cy,rr=geom; g=math.hypot(u-cx,v-cy)-r-rr
            else:
                g=P.pt_rect(u,v,geom)-r
            if g<worst: worst=g
            if g<0.1: blk.append((lab,on,l,round(g,3)))
    return worst,blk
try:
    fails=0
    for i,a in enumerate(adds_lines):
        g,blk=seg_gap(a['net'],a['lay'],a['u1'],a['v1'],a['u2'],a['v2'],a['w'])
        for j,b in enumerate(adds_lines):
            if i==j or b['net']==a['net'] or b['lay']!=a['lay']: continue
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
