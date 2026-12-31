# -*- coding: utf-8 -*-
"""R8-4: 清理6个由0.01~0.08mm微小台阶产生的90°角"""
import json,sys,math,importlib.util
spec=importlib.util.spec_from_file_location('R','r7_router.py'); R=importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
R.HOLE_RHO=[(69.84,25.05,0.50),(60.84,33.35,0.40),(64.0,33.7,0.45),(67.0,33.7,0.45),(45.65,32.80,0.50),(53.65,32.80,0.50),(38.98,30.25,0.65),(33.02,30.25,0.65)]
R.HOLES=[(h[0],h[1],h[2]) for h in R.HOLE_RHO]
C=R.init('dump_R8e.json')
DEL=[]; NEW=[]; FAIL=[]
def fl(net,lay,u1,v1,u2,v2,tol=0.02):
    for l in C['lines']:
        if l['id'] in DEL or l['net']!=net or l['lay']!=lay: continue
        if (abs(l['u1']-u1)<tol and abs(l['v1']-v1)<tol and abs(l['u2']-u2)<tol and abs(l['v2']-v2)<tol) or (abs(l['u1']-u2)<tol and abs(l['v1']-v2)<tol and abs(l['u2']-u1)<tol and abs(l['v2']-v1)<tol): return l
    return None
def rep(net,lay,old,new,w):
    for seg in old:
        l=fl(net,lay,*seg)
        if l: DEL.append(l['id'])
        else: print('MISS',net,lay,seg); FAIL.append(('miss',net,seg))
    # remove deleted from C lines for clearance test
    C['lines']=[l for l in C['lines'] if l['id'] not in DEL]
    R.C=C; R.rebuild()
    for seg in new:
        u1,v1,u2,v2=map(lambda x:round(x,2),seg)
        wc,b=R.check_seg(net,lay,u1,v1,u2,v2,w)
        print('  ',net,'L%d'%lay,(u1,v1),(u2,v2),'w%d worst %.3f'%(w,wc),b[:3])
        if wc<0.095: FAIL.append(('bad',net,lay,(u1,v1,u2,v2),round(wc,3)))
        NEW.append(dict(net=net,lay=lay,u1=u1,v1=v1,u2=u2,v2=v2,w=w))
print('1 GND')
rep('GND',1,[(58.44,9.71,58.44,9.7),(58.44,9.7,59.6,9.7)],[(58.44,9.71,59.6,9.7)],10)
print('2 3V3')
rep('3V3',2,[(66.11,24.25,66.08,24.25),(66.08,24.63,66.08,24.25),(66.05,24.67,66.08,24.63)],[(66.11,24.25,66.05,24.67)],10)
print('3 USB_DP')
rep('USB_DP',1,[(36.55,29.7,36.55,29.78),(36.55,29.78,36,29.78)],[(36.55,29.7,36.47,29.78),(36.47,29.78,36,29.78)],10)
print('4 4G_PWRKEY')
rep('4G_PWRKEY',1,[(52.35,9.69,52.35,9.7),(53.25,9.7,52.35,9.7)],[(52.35,9.69,53.25,9.7)],10)
print('5 SW_L1')
rep('SW_L1',2,[(9.77,19.5,9.77,19.47),(12.03,19.5,9.77,19.5)],[(12.03,19.5,9.77,19.47)],10)
rep('SW_L1',2,[(8.71,19.47,8.71,19.5),(8.71,19.5,8.56,19.5)],[(8.71,19.47,8.56,19.5)],10)
print('dels',len(DEL),'new',len(NEW),'fails',len(FAIL))
json.dump({'dels':DEL,'lines':NEW,'vias':[]},open('edits_r8d.json','w',encoding='utf-8'),ensure_ascii=False)
