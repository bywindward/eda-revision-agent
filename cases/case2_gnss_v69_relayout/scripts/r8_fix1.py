# -*- coding: utf-8 -*-
"""R8-1: 清理屏边电容(C9/C10/C11/C25/C35/C36/C30) + SW1 转90朝向板外 -> 删旧铜+45°短驳"""
import json,sys,math,importlib.util
spec=importlib.util.spec_from_file_location('R','r7_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
C=R.init('dump_R8b.json')
R.HOLE_RHO=[(69.84,25.05,0.50),(60.84,33.35,0.40),(64.0,33.7,0.45),(67.0,33.7,0.45),
            (45.65,32.80,0.50),(53.65,32.80,0.50),(38.98,30.25,0.65),(33.02,30.25,0.65)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
DEL=set(); NEW_L=[]; NEW_V=[]; EXTRA=[]; LOG=[]; FAIL=[]
def log(*a):
    s=' '.join(str(x) for x in a); LOG.append(s); print(s,flush=True)
def fl(net,lay,u1,v1,u2,v2,tol=0.03):
    for l in C['lines']:
        if l['id'] in DEL or l['net']!=net or l['lay']!=lay: continue
        if (abs(l['u1']-u1)<tol and abs(l['v1']-v1)<tol and abs(l['u2']-u2)<tol and abs(l['v2']-v2)<tol) or (abs(l['u1']-u2)<tol and abs(l['v1']-v2)<tol and abs(l['u2']-u1)<tol and abs(l['v2']-v1)<tol): return l
def dl(net,lay,a,b,c,d,why=''):
    l=fl(net,lay,a,b,c,d)
    if l: DEL.add(l['id'])
    else: log('MISS line',net,lay,(a,b),(c,d)); FAIL.append(('missline',net,a,b,c,d))
def dv(net,u,v):
    for x in C['vias']:
        if x['id'] in DEL: continue
        if x['net']==net and abs(x['u']-u)<0.03 and abs(x['v']-v)<0.03: DEL.add(x['id']); return
    log('MISS via',net,u,v); FAIL.append(('missvia',net,u,v))
def add_line(net,lay,u1,v1,u2,v2,w=10,check=True):
    u1,v1,u2,v2=round(u1,2),round(v1,2),round(u2,2),round(v2,2)
    if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: return
    if check:
        wc,b=R.check_seg(net,lay,u1,v1,u2,v2,w,extra=EXTRA)
        if wc<0.105:
            log('  BADSEG %-7s L%-2d (%s,%s)-(%s,%s) worst %.3f'%(net,lay,u1,v1,u2,v2,wc),b[:4]); FAIL.append(('seg',net,lay,u1,v1,u2,v2,round(wc,3)))
    rec=dict(net=net,lay=lay,u1=u1,v1=v1,u2=u2,v2=v2,w=int(w)); NEW_L.append(rec)
    C['lines'].append(dict(rec,id='nw%05d'%len(NEW_L)))
    EXTRA.append((lay,'seg',net,(u1,v1,u2,v2,w*R.MIL),'virt'))
def add_via(net,u,v,check=True):
    u,v=round(u,2),round(v,2)
    if check:
        wc,b=R.check_via(net,u,v,extra=EXTRA)
        if wc<0.105:
            log('  BADVIA %-7s (%s,%s) worst %.3f'%(net,u,v,wc),b[:5]); FAIL.append(('via',net,u,v,round(wc,3)))
    rec=dict(net=net,u=u,v=v,d=23.622,h=11.811); NEW_V.append(rec)
    C['vias'].append(dict(rec,id='nv%05d'%len(NEW_V)))
    for lay in R.LAYERS: EXTRA.append((lay,'circ',net,(u,v,23.622*R.MIL/2),'virt'))
# ---------------- deletions ----------------
# SW1 old stubs
for a in [('GND',2,62.18,35.17,63.08,35.17),('GND',2,63.08,35.17,64.25,34),('VSYS',2,58.65,30.84,58.65,32.9),('VSYS',2,58.65,32.9,59.75,34),('PWR_EN',2,62.14,33.67,62.48,34),('PWR_EN',2,62.48,34,62.75,34)]: dl(*a)
dv('PWR_EN',62.14,33.67)
for a in [(57.4,32.5,61.15,32.5),(57.52,28.95,57.4,32.5),(61.15,32.5,61.15,32.75),(61.15,32.75,61.4,32.75),(61.4,32.75,61.4,33),(61.33,33,61.65,33),(61.4,33,61.65,33),(61.65,33,61.65,33.5),(61.65,33.5,62.14,33.57),(62.14,33.57,62.14,33.67)]:
    dl('PWR_EN',18,*a)
# C9-C25 stubs in u31..44 v0.9..3.45 on L2 GND/3V3
for l in list(C['lines']):
    if l['id'] in DEL or l['lay']!=2: continue
    if l['net'] in ('GND','3V3') and 31.0<=min(l['u1'],l['u2']) and max(l['u1'],l['u2'])<=44.0 and min(l['v1'],l['v2'])>=0.9 and max(l['v1'],l['v2'])<=3.45:
        DEL.add(l['id'])
for net,u,v in [('3V3',34.17,1.05),('3V3',35.95,1.98),('3V3',38.47,3.39),('3V3',41.44,3.4),('GND',37.65,3.37),('GND',39.78,3.38),('GND',43.34,2.6)]: dv(net,u,v)
# C35/C36 stubs
for a in [('3V3',2,22.5,1.62,22.57,1.55),('3V3',2,22.57,1.55,24.23,1.55),('3V3',2,24.23,1.55,24.78,2.1),('3V3',2,21.75,2.72,21.75,2.37),('3V3',2,21.75,2.37,22.5,1.62),
          ('GND',2,22.5,2.58,22.5,3.45),('GND',2,22.5,3.45,21.8,4.14),('GND',2,23.82,2.1,23.34,2.58),('GND',2,23.34,2.58,22.5,2.58)]: dl(*a)
dv('GND',21.8,4.14)
# C30 old stubs
dl('VUSB',2,49.3,10.82,50.53,10.82)
dl('GND',2,49.99,13.06,49.3,12.37)
# split VUSB diagonal for T
dl('VUSB',2,50.53,10.82,51.56,9.79)
log('deletions',len(DEL))
C['lines']=[l for l in C['lines'] if l['id'] not in DEL]
C['vias']=[v for v in C['vias'] if v['id'] not in DEL]
R.C=C; R.rebuild()
# ---------------- additions ----------------
# SW1: VSYS B layer
add_line('VSYS',2,58.65,30.84,59.79,29.70)
add_line('VSYS',2,59.79,29.70,65.95,29.70)
add_line('VSYS',2,65.95,29.70,67.75,31.50)
# PWR_EN inner + via + B stub
add_line('PWR_EN',18,57.52,28.95,62.50,28.95)
add_line('PWR_EN',18,62.50,28.95,64.10,30.55)
add_via('PWR_EN',64.10,30.55)
add_line('PWR_EN',2,64.10,30.55,64.75,31.20)
add_line('PWR_EN',2,64.75,31.20,64.75,31.50)
# GND B stub + via
add_line('GND',2,63.25,31.50,62.40,32.35)
add_line('GND',2,62.40,32.35,62.40,32.80)
add_via('GND',62.40,32.80)
# C9-C25 vias + stubs (C9 GND uses existing via 05a3 at34.2,1.8 in-pad)
for ref,net,pu,pv,vu,vv in [
    ('C9','3V3',32.63,1.70,32.63,0.85),
    ('C10','3V3',35.33,1.70,35.33,0.85),('C10','GND',36.88,1.70,36.88,0.85),
    ('C11','3V3',38.22,1.70,38.22,0.85),('C11','GND',39.77,1.70,39.77,0.85),
    ('C25','3V3',41.03,1.70,41.03,0.85),('C25','GND',42.58,1.70,42.58,0.85),
    ('C35','3V3',20.52,1.70,20.52,0.85),('C35','GND',21.48,1.70,21.48,0.85),
    ('C36','GND',23.72,1.70,23.72,0.85),('C36','3V3',24.68,1.70,24.68,0.85)]:
    add_via(net,vu,vv)
    add_line(net,2,pu,pv,vu,vv)
# C30 VUSB join + GND to via (50.51,13.0)
add_line('VUSB',2,50.53,10.82,51.20,10.15)
add_line('VUSB',2,51.20,10.15,51.56,9.79)
add_line('VUSB',2,51.20,11.03,51.20,10.15)
add_line('GND',2,51.20,12.57,50.77,13.00)
add_line('GND',2,50.77,13.00,50.51,13.00)
log('TOTAL dels %d newlines %d newvias %d FAILS %d'%(len(DEL),len(NEW_L),len(NEW_V),len(FAIL)))
for f in FAIL: log('  FAIL',f)
json.dump({'dels':sorted(DEL),'lines':NEW_L,'vias':NEW_V},open('edits_r8a.json','w',encoding='utf-8'),ensure_ascii=False)
open('r8_fix1.log','w',encoding='utf-8').write('\n'.join(LOG))
