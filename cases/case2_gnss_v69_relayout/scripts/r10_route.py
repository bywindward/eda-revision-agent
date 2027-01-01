# -*- coding: utf-8 -*-
import json,sys,math,time,importlib.util
spec=importlib.util.spec_from_file_location('R','r9_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
C=R.init('dump_R10c.json')
PAD={(p['ref'],str(p['num'])):p for p in C['pads']}
NEW_L=[]; NEW_V=[]; _k=[0]
def add_line(net,lay,u1,v1,u2,v2,w=10):
    u1,v1,u2,v2=round(u1,2),round(v1,2),round(u2,2),round(v2,2)
    if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: return
    rec=dict(net=net,lay=lay,u1=u1,v1=v1,u2=u2,v2=v2,w=w); NEW_L.append(rec)
    C['lines'].append(dict(rec,id='rt%05d'%len(NEW_L))); R.C=C; R.rebuild()
def add_via(net,u,v):
    u,v=round(u,2),round(v,2)
    if any(x['net']==net and math.hypot(x['u']-u,x['v']-v)<0.05 for x in C['vias']): return
    rec=dict(net=net,u=u,v=v,d=23.622,h=11.811); NEW_V.append(rec)
    C['vias'].append(dict(rec,id='rv%05d'%len(NEW_V))); R.C=C; R.rebuild()
def proxy(net,u,v,lay):
    _k[0]+=1; ref='__P%d'%_k[0]; R.comp_face[ref]=lay
    return dict(ref=ref,num='t',net=net,u=round(u,2),v=round(v,2),pad=['RECT',1,1,0],rot=0)
def conn(net,pa,pb,tag,w=10):
    for vc,pref,pc in [(14,None,1.5),(22,None,1.0),(10,None,0.8),(8,None,0.5),(14,2,1.0),(14,1,1.0),(14,16,1.0),(26,None,1.0)]:
        t=time.time(); res=R.connect(net,pa,pb,prefer_layer=pref,via_cost=vc,prefer_cost=pc,extra=(),w_mil=w,octo=True)
        if res is not None:
            for (lay,u1,v1,u2,v2) in res['segs']:
                if abs(u1-u2)<0.01 and abs(v1-v2)<0.01: continue
                add_line(net,lay,u1,v1,u2,v2,w)
            for (l1,vv,l2) in res['vias']: add_via(net,vv[0],vv[1])
            print('OK  %-14s %-16s segs %d vias %d (%.1fs)'%(net,tag,len(res['segs']),len(res['vias']),time.time()-t)); return True
    print('FAIL %-14s %-16s'%(net,tag)); return False

res={}
# gates -> 3V3 plane via
for ref in ('Q7','Q8'):
    p=PAD[(ref,'1')]; pu,pv=p['u'],p['v']; found=False; cands=[]
    for rr in [round(0.45+0.05*i,2) for i in range(0,21)]:
        for k in range(36):
            a=math.radians(k*10); u=round(pu+rr*math.cos(a),2); v=round(pv+rr*math.sin(a),2)
            cands.append((rr,u,v))
    for rr,u,v in cands:
        if not (0.6<u<71.4 and 0.6<v<35.5): continue
        wv,b=R.check_via('3V3',u,v)
        if wv<0.13: continue
        ws,bs=R.check_seg('3V3',2,pu,pv,u,v,10.0)
        if ws<0.105: continue
        add_via('3V3',u,v); add_line('3V3',2,pu,pv,u,v)
        print('OK  gate %s.1 -> 3V3 via (%.2f,%.2f) d%.2f wv%.2f ws%.2f'%(ref,u,v,rr,wv,ws)); found=True; break
    res[ref+'.G']=found
# VSYS to LED4.4 & C39.1
res['LED4.4']=conn('VSYS',PAD[('LED4','4')],proxy('VSYS',70.65,24.6,1),'LED4.4->F line')
if not conn('VSYS',PAD[('C39','1')],PAD[('LED4','4')],'C39.1->LED4.4'):
    res['C39.1']=conn('VSYS',PAD[('C39','1')],proxy('VSYS',70.65,25.6,1),'C39.1->F line')
# S signals to U1
res['Q7.S']=conn('4G_RST_ESP',PAD[('Q7','2')],PAD[('U1','33')],'Q7.2->U1.33')
res['Q8.S']=conn('4G_BOOT_ESP',PAD[('Q8','2')],PAD[('U1','35')],'Q8.2->U1.35')
# D to existing vias
res['Q7.D']=conn('4G_RESET',PAD[('Q7','3')],proxy('4G_RESET',69.89,14.37,2),'Q7.3->via')
res['Q8.D']=conn('4G_BOOT',PAD[('Q8','3')],proxy('4G_BOOT',68.99,11.8,2),'Q8.3->via')
print('RES',res)
json.dump({'dels':['d74d317aaaa7f6a2'],'lines':NEW_L,'vias':NEW_V},open('edits_r10a.json','w',encoding='utf-8'),ensure_ascii=False)
print('newL',len(NEW_L),'newV',len(NEW_V))
