# -*- coding: utf-8 -*-
"""R6: J5 TF 卡槽原地转 270（卡口朝底边+U 型口朝外）+ R33 挪右下角 后的重布"""
import sys, json, math, time, importlib.util
spec=importlib.util.spec_from_file_location('rr','r4_router_pre_v2_20261231.py')
R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
# R4.1 holes + rotated J5 peg holes
R.HOLE_RHO=[(52.84,6.74,0.50),(43.84,15.04,0.40),(62.50,31.80,0.50),(65.50,31.80,0.50),
            (55.85,32.20,0.50),(63.85,32.20,0.50)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
C = R.init('dump_R6e.json')
PAD = {(p['ref'], str(p['num'])): p for p in C['pads']}
DEL=set(); NEW_L=[]; NEW_V=[]; EXTRA=[]; LOG=[]
_cnt=[0]
def log(*a):
    s=' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)
def add_line(net, lay, u1, v1, u2, v2, w):
    if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: return
    rec=dict(net=net, lay=lay, u1=round(u1,2), v1=round(v1,2), u2=round(u2,2), v2=round(v2,2), w=int(w))
    NEW_L.append(rec); _cnt[0]+=1
    C['lines'].append(dict(rec, id='nw%05d'%_cnt[0]))
    EXTRA.append((lay,'seg',net,(u1,v1,u2,v2,w*R.MIL),'virt'))
def add_via(net,u,v):
    for x in NEW_V:
        if x['net']==net and math.hypot(x['u']-u, x['v']-v)<0.05: return
    for x in C['vias']:
        if x['net']==net and math.hypot(x['u']-u, x['v']-v)<0.05: return
    NEW_V.append(dict(net=net,u=round(u,2),v=round(v,2),d=23.622,h=11.811)); _cnt[0]+=1
    C['vias'].append(dict(net=net,u=round(u,2),v=round(v,2),d=23.622,h=11.811,id='nv%05d'%_cnt[0]))
    for lay in R.LAYERS: EXTRA.append((lay,'circ',net,(u,v,23.622*R.MIL/2),'virt'))

# ---------- 1. deletions ----------
def del_line(pred, why):
    n=0
    for l in C['lines']:
        if l['id'] in DEL: continue
        if pred(l):
            DEL.add(l['id']); n+=1
            if n<=40: log('  DEL L %-12s L%-2d w%-2d (%s,%s)-(%s,%s) [%s]'%(l['net'],l['lay'],l['w'],l['u1'],l['v1'],l['u2'],l['v2'],why))
    return n
def del_via(pred, why):
    n=0
    for v in C['vias']:
        if v['id'] in DEL: continue
        if pred(v):
            DEL.add(v['id']); n+=1; log('  DEL V %-12s (%s,%s) [%s]'%(v['net'],v['u'],v['v'],why))
    return n

# SD_CS old J5/R33 branch
del_line(lambda l: l['net']=='SD_CS' and max(l['u1'],l['u2'])>=64.0, 'SD_CS old branch')
del_via(lambda v: v['net']=='SD_CS' and v['u']>=64.0, 'SD_CS old via')
# SD_MISO old tail
del_line(lambda l: l['net']=='SD_MISO' and min(l['u1'],l['u2'])>=55.6 and max(l['v1'],l['v2'])<=23.3, 'SD_MISO old tail')
# LCD_MOSI old tail
del_line(lambda l: l['net']=='LCD_MOSI' and l['lay']==1 and max(l['u1'],l['u2'])>57.4, 'LCD_MOSI old tail')
del_via(lambda v: v['net']=='LCD_MOSI' and v['u']>57.0, 'LCD_MOSI old via')
# LCD_SCLK old branch beyond (58.9,18.75)
del_line(lambda l: l['net']=='LCD_SCLK' and (max(l['u1'],l['u2'])>58.95 or (min(l['u1'],l['u2'])>=58.89 and max(l['v1'],l['v2'])>18.8)), 'LCD_SCLK old branch')
del_via(lambda v: v['net']=='LCD_SCLK' and v['u']>60.0 and v['v']>20, 'LCD_SCLK old via')
# 3V3 old J5.4 F stub only (B chain keeps C39/LED4 supply)
del_line(lambda l: l['net']=='3V3' and l['lay']==1 and min(l['u1'],l['u2'])>=65.4 and min(l['v1'],l['v2'])>=25.5 and max(l['v1'],l['v2'])<=26.4, '3V3 old J5.4 stub')
# GND old J5 stubs
del_line(lambda l: l['net']=='GND' and l['id'] in ('43bdec018fc77124','0d0731da671d927b','7c2a1dbf5b22a783','c7d0782ff35d352e','94d033cda22179bd','5b029d67b07bcab7','2be9567ffde52fad','54ca3ac87e099be9'), 'GND old J5 stub')
del_via(lambda v: v['id'] in ('3ace32d5094a4b9f','338aea30bcbf6e5d','e76374337ad246ad'), 'GND old J5 via')
# 4G_RXD_1V8 old F run (keep via 41.9,20.5 + inner16 + U9 stub)
del_line(lambda l: l['net']=='4G_RXD_1V8' and l['lay']==1 and 41.8<=min(l['u1'],l['u2']) and max(l['u1'],l['u2'])<=62.0, '4G_RXD old F run')
# 4G_TXD_1V8 old F run: delete all except U9-side stub (u<30)
del_line(lambda l: l['net']=='4G_TXD_1V8' and l['lay']==1 and max(l['u1'],l['u2'])>=30.0, '4G_TXD old F run')

log('total DEL', len(DEL))
C['lines']=[l for l in C['lines'] if l['id'] not in DEL]
C['vias']=[v for v in C['vias'] if v['id'] not in DEL]
R.C=C; R.rebuild()

# ---------- 2. manual clean lines ----------
# check helper
def chk_seg(net,lay,u1,v1,u2,v2,w):
    c=R.check_seg(net,lay,u1,v1,u2,v2,w,extra=EXTRA)
    return c

# ---------- 3. connect ----------
def connect_to(net, pa, tu, tv, tlayer, w=10.0, via_cost=14, prefer_layer=None, prefer_cost=1.5, tag=''):
    proxy=dict(ref='__GP', num='x', net=net, u=round(tu,2), v=round(tv,2), pad=['RECT',1,1,0], rot=0)
    R.comp_face['__GP']=tlayer
    R.C['pads'].append(proxy)
    t=time.time()
    try:
        res=R.connect(net, pa, proxy, prefer_layer=prefer_layer, via_cost=via_cost, prefer_cost=prefer_cost, extra=EXTRA, w_mil=w)
    finally:
        R.C['pads'].pop()
    if res is None:
        log('  FAIL connect %s %s.%s -> (%.2f,%.2f)L%d %s'%(net, pa['ref'], pa['num'], tu, tv, tlayer, tag)); return False
    for (lay,u1,v1,u2,v2) in res['segs']:
        if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
        add_line(net, lay, u1, v1, u2, v2, w)
    for (l1,vv,l2) in res['vias']:
        add_via(net, vv[0], vv[1])
    log('  ok connect %-12s %s.%s -> (%.2f,%.2f)L%d  segs %d vias %d (%.1fs)'%(net, pa['ref'], pa['num'], tu, tv, tlayer, len(res['segs']), len(res['vias']), time.time()-t))
    return True

def try_connect(net, pa, tu, tv, tl, w=10.0, tag=''):
    for vc, pref in [(14,None),(22,None),(10,None),(14,1),(14,2),(14,16),(14,15),(14,17),(26,None),(8,1),(18,15),(18,16)]:
        if connect_to(net, pa, tu, tv, tl, w=w, via_cost=vc, prefer_layer=pref, tag=tag): return True
    return False

ORDER=[]
# 3V3 first: connect J5.4 to existing 3V3 via (57.65,23.5)
ORDER.append(('3V3', PAD[('J5','4')], 57.65, 23.5, 1, 12, '3V3->via57.65'))
# short local ones first (adds obstacles for later)
ORDER.append(('SD_MISO',  PAD[('J5','7')], 55.5, 23.25, 1, 10, 'SD_MISO->trunk'))
ORDER.append(('LCD_MOSI', PAD[('J5','3')], 56.0, 27.0, 15, 10, 'LCD_MOSI->L15'))
ORDER.append(('LCD_SCLK', PAD[('J5','5')], 56.0, 18.75, 16, 10, 'LCD_SCLK->L16'))
ORDER.append(('SD_CS',    PAD[('J5','2')], 59.4, 24.06, 16, 10, 'SD_CS->trunk'))
ORDER.append(('SD_CS',    PAD[('R33','1')], 61.95, 21.2, 1, 10, 'R33.1->J5.2'))
ORDER.append(('4G_RXD_1V8', PAD[('U8','17')], 41.9, 20.5, 1, 10, 'RXD->via41.9 F'))
ORDER.append(('4G_TXD_1V8', PAD[('U8','18')], 34.65, 24.75, 1, 10, 'TXD->via34.65 F'))
fails=[]
for net, pa, tu, tv, tl, w, tag in ORDER:
    if not try_connect(net, pa, tu, tv, tl, w=w, tag=tag): fails.append((tag,net))

# R33.2 GND new via
log('--- GND R33.2 new via')
p2=PAD[('R33','2')]
found=False; cands=[]
for iu in range(-8,9):
    for iv in range(-8,9):
        u=round(p2['u']+iu*0.2,2); v=round(p2['v']+iv*0.2,2)
        d=math.hypot(u-p2['u'],v-p2['v'])
        if d<0.55: continue
        cands.append((d,u,v))
cands.sort()
for d,u,v in cands:
    if not (0.6<u<73.2 and 0.6<v<35.4): continue
    wv,bl=R.check_via('GND', u, v, extra=EXTRA)
    if wv<0.13: continue
    ws,bs=R.check_seg('GND', 1, p2['u'], p2['v'], u, v, 10.0, extra=EXTRA)
    if ws<0.11: continue
    add_via('GND', u, v); add_line('GND', 1, p2['u'], p2['v'], u, v, 10)
    log('  GND R33.2 -> via(%.2f,%.2f) d%.2f viaC %.2f segC %.2f'%(u,v,d,wv,ws)); found=True; break
if not found: log('  GND R33.2 NO VIA (rely on pour)')

json.dump({'dels':sorted(DEL), 'lines':NEW_L, 'vias':NEW_V}, open('edits_r6.json','w',encoding='utf-8'), ensure_ascii=False)
log('=== TOTAL dels %d lines %d vias %d FAILS %s'%(len(DEL), len(NEW_L), len(NEW_V), fails))
open('r6_fix.log','w',encoding='utf-8').write('\n'.join(LOG))
