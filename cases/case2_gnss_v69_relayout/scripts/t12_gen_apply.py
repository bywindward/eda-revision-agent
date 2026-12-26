# -*- coding: utf-8 -*-
"""生成 T12 应用脚本 t12_apply.js（移动器件 + 位号旋转对齐 + 板框 polyline 72.0x36.1 + 清空旧布线）。
   EDA 坐标: X = 500 + (36.1 - v)*39.3701, Y = -u*39.3701
"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
MIL = 39.3701
MOVES = {
    'U1':  (33.0, 11.1, 180),
    'TP1': (4.6, 30.6, 0), 'TP2': (6.6, 30.6, 0), 'TP3': (8.6, 30.6, 0), 'TP4': (10.6, 30.6, 0),
    'TP5': (12.6, 30.6, 0), 'TP6': (14.6, 30.6, 0), 'TP7': (16.6, 30.6, 0),
    'LED1': (70.6, 16.2, 90), 'LED2': (70.6, 19.1, 90), 'LED3': (70.6, 22.0, 90),
    'LED4': (70.2, 25.0, 0), 'C39': (67.1, 25.55, 0),
    'U12': (57.0, 29.0, 270), 'C37': (59.9, 27.6, 0), 'C35': (59.9, 29.0, 0), 'C36': (59.9, 30.4, 0),
    'U13': (64.0, 29.0, 90), 'C38': (66.9, 27.8, 0),
    'J3': (16.0, 28.8, 90),
}
# 位号锚点覆盖（u, v, rot）——其余位号自动：angle 取器件旋转角，若翻转 180° 则锚点沿 u 镜像
OVERRIDE = {
    'U1':   (43.70, 24.40, 270),   # 器件原地转 180°(eda 90->270)，位号移到模组右下外侧、朝上排字
    'LED4': (67.80, 26.50, 90),    # 右缘 LED4 下方空位
    'C39':  (65.80, 22.60, 90),    # C39 上方空位
}
for i in range(7):
    u, v = MOVES['TP%d' % (i + 1)][:2]
    OVERRIDE['TP%d' % (i + 1)] = (round(u - 0.55, 2), round(v + 0.85, 2), 90)   # 每个焊盘正下方竖排，不压邻焊盘

def eda(u, v):
    return [round(500 + (36.1 - v) * MIL, 3), round(-u * MIL, 3)]
targets = []
for ref, (u, v, rl) in MOVES.items():
    X, Y = eda(u, v)
    targets.append([ref, X, Y, (rl + 90) % 360])
ovr = [[ref, eda(u, v)[0], eda(u, v)[1], rot] for ref, (u, v, rot) in OVERRIDE.items()]
tpl = r'''const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  if(!pcbs||!pcbs.length) return JSON.stringify({noPcb:true});
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const T=__TARGETS__; const OVR=__OVR__;
  const norm=r=>{ let a=Math.round((r%360+360)%360); if(a===360)a=0; return a; };
  // ---- 1) clear old traces/vias/pours ----
  const lIds=(await eda.pcb_PrimitiveLine.getAll()).map(l=>l.getState_PrimitiveId());
  let nl=0; for(const id of lIds){ try{ if(await eda.pcb_PrimitiveLine.delete(id)) nl++; }catch(e){} }
  const vIds=(await eda.pcb_PrimitiveVia.getAll()).map(v=>v.getState_PrimitiveId());
  let nv=0; for(const id of vIds){ try{ if(await eda.pcb_PrimitiveVia.delete(id)) nv++; }catch(e){} }
  const pIds=(await eda.pcb_PrimitivePour.getAll()).map(p=>p.getState_PrimitiveId());
  let np=0; for(const id of pIds){ try{ if(await eda.pcb_PrimitivePour.delete(id)) np++; }catch(e){} }
  out.del={lines:nl,vias:nv,pours:np};
  await sleep(600);
  // ---- 2) move components ----
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const errs=[]; let moved=0;
  for(const [ref,X,Y,rot] of T){ const c=by[ref]; if(!c){ errs.push([ref,'missing']); continue; }
    try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:X,y:Y,rotation:rot}); moved++; }catch(e){ errs.push([ref,String(e&&e.message||e).slice(0,80)]); } }
  out.moved=moved; out.moveErrs=errs;
  await sleep(800);
  // ---- 3) outline polyline -> 72.0 x 36.1 ----
  try{
    const pg=eda.pcb_MathPolygon.createPolygon(['R',500,0,1421.26,2834.65,0,0]);
    const pls=await eda.pcb_PrimitivePolyline.getAll(); const pl=pls.find(p=>p.getState_Layer()===11)||pls[0];
    await eda.pcb_PrimitivePolyline.modify(pl.getState_PrimitiveId(),{polygon:pg});
    out.poly=JSON.stringify((await eda.pcb_PrimitivePolyline.getAll())[0].getState_Polygon());
  }catch(e){ out.polyErr=String(e&&e.message||e).slice(0,150); }
  // ---- 4) designators: rotate to component angle, 180-flip mirrors anchor along u ----
  comps=await eda.pcb_PrimitiveComponent.getAll(); by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const ovr={}; for(const [ref,X,Y,r] of OVR) ovr[ref]=[X,Y,r];
  const changed=[]; const derr=[]; let matchedBefore=0, mismBefore=0, seen=0;
  for(const c of comps){
    const ref=c.getState_Designator(); const cid=c.getState_PrimitiveId(); const crot=norm(c.getState_Rotation()); const cx=c.getState_X(), cy=c.getState_Y();
    let ats=[]; try{ ats=await eda.pcb_PrimitiveAttribute.getAll(cid); }catch(e){ continue; }
    const da=ats.find(a=>a.getState_Key()==='Designator'); if(!da) continue;
    seen++;
    const old=norm(da.getState_Rotation()); const ox=da.getState_X(), oy=da.getState_Y();
    if(old===crot) matchedBefore++; else mismBefore++;
    if(ovr[ref]){ const [X,Y,R]=ovr[ref]; try{ await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{rotation:R,x:X,y:Y}); changed.push([ref,old,'->',R,'ovr']); }catch(e){ derr.push([ref,String(e&&e.message||e).slice(0,60)]); } continue; }
    if(old!==crot){
      const delta=((crot-old)%360+360)%360;
      let nx=ox, ny=oy;
      if(delta===180){ ny=2*cy-oy; nx=ox; }   // mirror along u (EDA Y)
      try{ await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{rotation:crot,x:nx,y:ny}); changed.push([ref,old,crot,delta]); }catch(e){ derr.push([ref,String(e&&e.message||e).slice(0,60)]); }
    }
  }
  out.des={seen:seen, matchedBefore:matchedBefore, mismatchBefore:mismBefore, changed:changed.length, list:changed, errs:derr};
  await sleep(600);
  out.save=await eda.pcb_Document.save(); await sleep(800);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
'''
js = tpl.replace('__TARGETS__', json.dumps(targets)).replace('__OVR__', json.dumps(ovr))
open(os.path.join(HERE, 't12_apply.js'), 'w', encoding='utf-8').write(js)
print('written t12_apply.js', len(js), 'targets', len(targets))
print('ovr', ovr)
