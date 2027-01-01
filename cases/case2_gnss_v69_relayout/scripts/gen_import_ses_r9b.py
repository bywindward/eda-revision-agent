# -*- coding: utf-8 -*-
"""R4: 生成 work_import_ses_r9b.js（把 r9.ses 导入 WORK_R4，修过孔、建 4 铺铜 1421.26x2834.65、重灌、DRC）
   用法: python gen_import_ses_t12.py [ses=r9.ses] [out=work_import_ses_r9b.js]
"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
ses_file = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'r9.ses')
out_js = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 'work_import_ses_r9b.js')
ses = open(ses_file, encoding='utf-8', errors='replace').read()
tpl = r"""const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const G=async(f)=>{ try{ const r=await f(); return r||[]; }catch(e){ return []; } };
const SES=__SES__;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  // clean old lines/vias/pours
  let nl=0,nv=0,np=0;
  for(const pass of [1,2]){
    for(const l of await G(()=>eda.pcb_PrimitiveLine.getAll())){ try{ await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId()); nl++; }catch(e){} }
    for(const v of await G(()=>eda.pcb_PrimitiveVia.getAll())){ try{ await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId()); nv++; }catch(e){} }
    for(const p of await G(()=>eda.pcb_PrimitivePour.getAll())){ try{ await eda.pcb_PrimitivePour.delete(p.getState_PrimitiveId()); np++; }catch(e){} }
    await sleep(800);
  }
  out.cleaned={lines:nl,vias:nv,pours:np};
  const f=new File([SES],'r9.ses',{type:'text/plain'});
  out.imp=await eda.pcb_Document.importAutoRouteSesFile(f);
  await sleep(4000);
  out.lines=(await G(()=>eda.pcb_PrimitiveLine.getAll())).length;
  out.vias=(await G(()=>eda.pcb_PrimitiveVia.getAll())).length;
  // fix vias (EDA SES importer swaps hole/diameter for via0)
  let nvf=0; const vErr=[];
  for(const v of await G(()=>eda.pcb_PrimitiveVia.getAll())){
    try{ await eda.pcb_PrimitiveVia.modify(v.getState_PrimitiveId(), {holeDiameter: 11.811, diameter: 23.622}); nvf++; }catch(e){ if(vErr.length<5) vErr.push(String(e&&e.message||e).slice(0,80)); }
  }
  out.viaFix=nvf; out.vErr=vErr; out.vErr=vErr;
  // pours
  const ZONES=[['GND',1,'GND_F'],['GND',2,'GND_B'],['GND',15,'GND_In1'],['3V3',18,'3V3_In4']];
  let nz=0; const zErr=[];
  for(const [net,layer,name] of ZONES){
    try{ const poly=eda.pcb_MathPolygon.createPolygon(['R',500,0,1421.26,2834.65,0,0]);
      await eda.pcb_PrimitivePour.create(net, layer, poly, 'solid', false, name, 5, 10, false); nz++;
    }catch(e){ zErr.push([name,String(e&&e.message||e).slice(0,100)]); }
  }
  out.zones=nz; out.zErr=zErr;
  await sleep(800);
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,150); }
  await sleep(2000);
  out.save=await eda.pcb_Document.save();
  await sleep(1500);
  try{ const d=await eda.pcb_Drc.checkDetailed(); out.drcTotal=d.totalCount; const by={}; for(const v of (d.violations||[])){ const k=v.errorType+' / '+v.ruleName; by[k]=(by[k]||0)+1; } out.drcBy=by; }catch(e){ out.drcErr=String(e&&e.message||e).slice(0,100); }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
"""
js = tpl.replace('__SES__', json.dumps(ses))
open(out_js, 'w', encoding='utf-8').write(js)
print('written', out_js, len(js), 'ses', len(ses))
