# -*- coding: utf-8 -*-
import sys, json, math
sys.path.insert(0, '.')
import r4_router as R
C = R.init('dump_R4_c2.json')
PAD = {(p['ref'], str(p['num'])): p for p in C['pads']}
DEL = set(); NEW_L = []; NEW_V = []; EXTRA = []; LOG = []
_cnt = [0]
def log(*a):
    s = ' '.join(str(x) for x in a); LOG.append(s); print(s, flush=True)
def add_line(net, lay, u1, v1, u2, v2, w):
    if abs(u1-u2) < 0.01 and abs(v1-v2) < 0.01: return
    rec = dict(net=net, lay=lay, u1=round(u1,2), v1=round(v1,2), u2=round(u2,2), v2=round(v2,2), w=int(w))
    NEW_L.append(rec); _cnt[0] += 1
    C['lines'].append(dict(rec, id='nw%05d' % _cnt[0]))
    EXTRA.append((lay, 'seg', net, (u1, v1, u2, v2, w*R.MIL), 'virt'))
def add_via(net, u, v):
    NEW_V.append(dict(net=net, u=round(u,2), v=round(v,2), d=23.622, h=11.811)); _cnt[0] += 1
    C['vias'].append(dict(net=net, u=round(u,2), v=round(v,2), d=23.622, h=11.811, id='nv%05d' % _cnt[0]))
    for lay in R.LAYERS: EXTRA.append((lay, 'circ', net, (u, v, 23.622*R.MIL/2), 'virt'))

# T1 GND A1B12 reroute via moved
log('T1 GND A1B12 via relocate')
for l in list(C['lines']):
    if l['net']=='GND' and abs(l['u1']-32.77)<0.05 and abs(l['v1']-28.8)<0.05 and abs(l['u2']-31.15)<0.05 and abs(l['v2']-28.75)<0.05:
        DEL.add(l['id']); log(' del gndL1', l['id'])
    if l['net']=='GND' and abs(l['u1']-31.15)<0.05 and abs(l['v1']-28.75)<0.05 and abs(l['u2']-31.2)<0.05 and abs(l['v2']-28.98)<0.05:
        DEL.add(l['id']); log(' del gndL2', l['id'])
for x in C['vias']:
    if x['net']=='GND' and abs(x['u']-31.15)<0.05 and abs(x['v']-28.75)<0.05:
        DEL.add(x['id']); log(' del gnd via', x['id'])
C['lines']=[l for l in C['lines'] if l['id'] not in DEL]; C['vias']=[v for v in C['vias'] if v['id'] not in DEL]; R.C=C; R.rebuild()
KO=[(30.9,28.4,32.45,31.2),(39.6,28.4,41.1,31.2)]
for r in KO:
    for lay in R.LAYERS: EXTRA.append((lay,'rect','__KO__',r,'KO'))
fake = dict(ref='J1', num='_', u=39.22, v=27.2, net='GND', pad=['RECT', 20, 20, 0], rot=0)
res = R.connect('GND', PAD[('J1','A1B12')], fake, prefer_layer=1, via_cost=18, extra=EXTRA, w_mil=10)
log(' A1B12 route', None if not res else (len(res['segs']), len(res['vias'])))
if res:
    for (lay,u1,v1,u2,v2) in res['segs']: add_line('GND', lay, u1, v1, u2, v2, 10)
    for (l1,vv,l2) in res['vias']: add_via('GND', vv[0], vv[1])

# T2 USB_DP duplicate vias remove second of each pair
log('T2 USB_DP dup vias')
for id_ in ['c5c4a46047561a8d','8142df88f98c1c64']:
    if any(x['id']==id_ for x in C['vias']): DEL.add(id_); log(' del via', id_)
C['vias']=[v for v in C['vias'] if v['id'] not in DEL]; R.C=C; R.rebuild()

# T3 VUSB via move further from 60.40,7.25
log('T3 VUSB via relocate')
for l in list(C['lines']):
    if l['net']=='VUSB':
        if (abs(l['u1']-56.65)<0.05 and abs(l['v1']-7.0)<0.05 and abs(l['u2']-60.55)<0.05 and abs(l['v2']-6.95)<0.05) or (abs(l['u2']-56.65)<0.05 and abs(l['v2']-7.0)<0.05 and abs(l['u1']-60.55)<0.05 and abs(l['v1']-6.95)<0.05):
            DEL.add(l['id']); log(' del vusb L16', l['id'])
        if (abs(l['u1']-60.55)<0.05 and abs(l['v1']-6.95)<0.05 and abs(l['u2']-61.3)<0.05 and abs(l['v2']-6.89)<0.05) or (abs(l['u2']-60.55)<0.05 and abs(l['v2']-6.95)<0.05 and abs(l['u1']-61.3)<0.05 and abs(l['v1']-6.89)<0.05):
            DEL.add(l['id']); log(' del vusb L2', l['id'])
for x in C['vias']:
    if x['net']=='VUSB' and abs(x['u']-60.55)<0.05 and abs(x['v']-6.95)<0.05:
        DEL.add(x['id']); log(' del vusb via', x['id'])
C['lines']=[l for l in C['lines'] if l['id'] not in DEL]; C['vias']=[v for v in C['vias'] if v['id'] not in DEL]; R.C=C; R.rebuild()
allv=[(x['u'],x['v']) for x in C['vias'] if not (x['net']=='VUSB')] + [(60.40,7.25)]
spot=None
for rr in [0.2*i for i in range(2,20)]:
    for k in range(16):
        ang=math.radians(k*22.5)
        u=round(60.55+rr*math.cos(ang),2); v=round(6.95+rr*math.sin(ang),2)
        if not (0.6<u<73.3 and 0.6<v<35.5): continue
        if min(math.hypot(u-ax,v-ay) for ax,ay in allv) < 0.62: continue
        wv, bl = R.check_via('VUSB', u, v, extra=EXTRA)
        if wv < 0.14: continue
        w1, b1 = R.check_seg('VUSB', 16, 56.65, 7.00, u, v, 12.0, extra=EXTRA)
        w2, b2 = R.check_seg('VUSB', 2, u, v, 61.30, 6.89, 12.0, extra=EXTRA)
        if w1 < 0.12 or w2 < 0.12: continue
        spot=(u,v,wv,w1,w2); break
    if spot: break
log(' spot', spot)
if spot:
    add_via('VUSB', spot[0], spot[1])
    add_line('VUSB', 16, 56.65, 7.00, spot[0], spot[1], 12)
    add_line('VUSB', 2, spot[0], spot[1], 61.30, 6.89, 12)

json.dump({'dels': sorted(DEL), 'lines': NEW_L, 'vias': NEW_V}, open('edits_fix3.json','w',encoding='utf-8'), ensure_ascii=False)
log('=== TOTAL dels %d lines %d vias %d' % (len(DEL), len(NEW_L), len(NEW_V)))
open('r4_fix3.log','w',encoding='utf-8').write('\n'.join(LOG))
