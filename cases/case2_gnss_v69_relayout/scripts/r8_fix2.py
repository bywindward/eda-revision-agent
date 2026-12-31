# -*- coding: utf-8 -*-
"""R8-2: BAT+ L17 staircase -> 干净45°折线；4G_ANT_RF -> 干净45°折线"""
import json,sys,math,importlib.util
spec=importlib.util.spec_from_file_location('R','r7_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
C=R.init('dump_R8c.json')
R.HOLE_RHO=[(69.84,25.05,0.50),(60.84,33.35,0.40),(64.0,33.7,0.45),(67.0,33.7,0.45),(45.65,32.80,0.50),(53.65,32.80,0.50),(38.98,30.25,0.65),(33.02,30.25,0.65)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
DEL=[]; NEW=[]; LOG=[]; FAIL=[]
def log(*a):
    s=' '.join(str(x) for x in a); LOG.append(s); print(s,flush=True)
def build(net,lay,segs):
    for l in list(C['lines']):
        if l['net']==net and l['lay']==lay:
            DEL.append(l['id'])
    C['lines']=[l for l in C['lines'] if not (l['net']==net and l['lay']==lay)]
    R.C=C; R.rebuild()
    for (u1,v1,u2,v2) in segs:
        u1,v1,u2,v2=round(u1,2),round(v1,2),round(u2,2),round(v2,2)
        w,b=R.check_seg(net,lay,u1,v1,u2,v2,10.0)
        if w<0.105: log(' BAD',net,lay,(u1,v1,u2,v2),round(w,3),b[:3]); FAIL.append((net,u1,v1,u2,v2,round(w,3)))
        NEW.append(dict(net=net,lay=lay,u1=u1,v1=v1,u2=u2,v2=v2,w=10))
# BAT+ L17 from via(37.13,31.68) to via(49.36,18.88)
bat=[(37.13,31.68,37.13,30.57),(37.13,30.57,46.46,21.24),(46.46,21.24,46.46,20.36),(46.46,20.36,47.94,18.88),(47.94,18.88,49.36,18.88)]
build('BAT+',17,bat)
# 4G_ANT_RF F from C24.2 (70,9.18) to J4.2 (70.97,3.2)
rf=[(70,9.18,70.9,8.28),(70.9,8.28,70.9,6.0),(70.9,6.0,71.15,5.75),(71.15,5.75,71.15,3.75),(71.15,3.75,70.97,3.57),(70.97,3.57,70.97,3.2)]
build('4G_ANT_RF',1,rf)
log('dels',len(DEL),'new',len(NEW),'fails',len(FAIL))
json.dump({'dels':DEL,'lines':NEW,'vias':[]},open('edits_r8b.json','w',encoding='utf-8'),ensure_ascii=False)
open('r8_fix2.log','w',encoding='utf-8').write('\n'.join(LOG))
