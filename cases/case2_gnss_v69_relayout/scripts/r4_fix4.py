# -*- coding: utf-8 -*-
"""U4 移 GNSS 下方 + R11 移出 SIM 通道 后的补线"""
import sys, json, math
sys.path.insert(0, '.')
import r4_router as R
C = R.init('dump_R4_c3.json')
PAD = {(p['ref'], str(p['num'])): p for p in C['pads']}
DEL=set(); NEW_L=[]; NEW_V=[]; EXTRA=[]; LOG=[]; _cnt=[0]
def log(*a):
    s=' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)
def add_line(net,lay,u1,v1,u2,v2,w):
    if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: return
    rec=dict(net=net,lay=lay,u1=round(u1,2),v1=round(v1,2),u2=round(u2,2),v2=round(v2,2),w=int(w))
    NEW_L.append(rec); _cnt[0]+=1; C['lines'].append(dict(rec,id='nw%05d'%_cnt[0]))
    EXTRA.append((lay,'seg',net,(u1,v1,u2,v2,w*R.MIL),'virt'))
def add_via(net,u,v):
    NEW_V.append(dict(net=net,u=round(u,2),v=round(v,2),d=23.622,h=11.811)); _cnt[0]+=1
    C['vias'].append(dict(net=net,u=round(u,2),v=round(v,2),d=23.622,h=11.811,id='nv%05d'%_cnt[0]))
    for lay in R.LAYERS: EXTRA.append((lay,'circ',net,(u,v,23.622*R.MIL/2),'virt'))
def conn(net,a,b,w,via_cost=18,prefer=None):
    pa=PAD[a] if isinstance(a,tuple) else a; pb=PAD[b] if isinstance(b,tuple) else b
    res=R.connect(net,pa,pb,prefer_layer=prefer,via_cost=via_cost,extra=EXTRA,w_mil=w)
    if res is None: log('  FAIL',net,a,b); return False
    for (lay,u1,v1,u2,v2) in res['segs']: add_line(net,lay,u1,v1,u2,v2,w)
    for (l1,vv,l2) in res['vias']: add_via(net,vv[0],vv[1])
    log('  ok',net,a,'->',b,'w%d segs %d vias %d'%(w,len(res['segs']),len(res['vias'])))
    return True
def route_retry(net,a,b,w):
    for vc,pref in [(18,None),(26,None),(10,None),(14,1),(14,16),(14,17),(8,2),(14,2)]:
        if conn(net,a,b,w,via_cost=vc,prefer=pref): return True
    return False

# GND: U4.2 -> U5.13 (GNSS 底部 GND 大焊盘, 短直线)
if not conn('GND',('U4','2'),('U5','13'),10,via_cost=18,prefer=1):
    log('  U4.2 GND FAIL')
log('--- VBCKP U4.1 -> R9.2')
if not route_retry('VBCKP',('U4','1'),('R9','2'),10):
    route_retry('VBCKP',('U4','1'),('U5','22'),10)
log('--- 3V3 R11.1 -> R31.1')
if not route_retry('3V3',('R11','1'),('R31','1'),12):
    route_retry('3V3',('R11','1'),('R28','1'),12)
log('--- IO0 R11.2 -> U1.27')
if not route_retry('IO0',('R11','2'),('U1','27'),10):
    route_retry('IO0',('R11','2'),('TP5','1'),10)
json.dump({'dels':sorted(DEL),'lines':NEW_L,'vias':NEW_V},open('edits_fix4.json','w',encoding='utf-8'),ensure_ascii=False)
log('=== TOTAL lines %d vias %d'%(len(NEW_L),len(NEW_V)))
open('r4_fix4.log','w',encoding='utf-8').write('\n'.join(LOG))
