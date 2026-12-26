# -*- coding: utf-8 -*-
import sys,json
sys.path.insert(0,'.')
import planner as P, astar_eda as A
PADS={(p['ref'],p['num']):p for p in P.C['pads']}
def pad(r,n): return PADS[(r,str(n))]
extra=[]
def add_extra(net,segs,vias):
    for (lay,u1,v1,u2,v2) in segs:
        if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
        if lay in A.LAYERS:
            extra.append((lay,'seg',net,(u1,v1,u2,v2,10*P.MIL),'virt'))
    for (l1,vv,l2) in vias:
        for lay in (1,2,15,16,17,18):
            extra.append((lay,'circ',net,(vv[0],vv[1],23.622*P.MIL/2),'virt'))
# RF_IN custom
rfin={'net':'GNSS_RF_IN','w':12,'segs':[(1,68.42,5.1,67.70,4.85),(1,67.70,4.85,66.6,4.6)],'vias':[]}
add_extra('GNSS_RF_IN',rfin['segs'],[])
routes=[rfin]
tests=[('GNSS_ANT',('J2','2'),('C14','1'),1,30,6),('GNSS_ANT',('C14','1'),('L1','2'),1,30,6),('VCC_RF',('L1','1'),('C13','1'),1,30,6),('VCC_RF',('C13','1'),('U5','9'),1,30,6),('USB_MOD_DP',('U8','59'),('TP8','1'),None,14,1.5),('USB_MOD_DM',('U8','60'),('TP9','1'),None,14,1.5),('GNSS_1PPS',('U5','3'),('R37','1'),None,14,1.5),('GNSS_1PPS',('R37','1'),('U1','4'),None,14,1.5),('SD_MISO',('J5','7'),('U1','21'),None,14,1.5)]
for net,a,b,pref,vc,pc in tests:
    pa,pb=pad(*a),pad(*b)
    res=A.connect(net,pa,pb,prefer_layer=pref,via_cost=vc,prefer_cost=pc,extra=extra)
    if not res: print(net,a,b,'NO PATH'); continue
    w=12 if net in ('GNSS_ANT','VCC_RF') else 10
    segs=res['segs']
    print('%-13s %s->%s segs %d vias %d L%s'%(net,a,b,len(segs),len(res['vias']),sorted(set(s[0] for s in segs))))
    add_extra(net,segs,res['vias'])
    routes.append({'net':net,'w':w,'segs':segs,'vias':res['vias']})
# U11 3V3 routes too (add to extra & routes file)
u11=[{'net':'3V3','w':10,'segs':[(2,36,12.1,35.9,11.25),(2,35.9,11.25,37.9,11.25),(2,37.9,11.25,37.9,10.5),(2,37.9,10.5,38.3,10.62)],'vias':[]},
     {'net':'3V3','w':10,'segs':[(2,36,13.5,37.9,13.5),(2,37.9,13.5,37.9,13.25),(2,37.9,13.25,38.3,13.32)],'vias':[]}]
routes+=u11
json.dump(routes,open('astar_routes.json','w'))
