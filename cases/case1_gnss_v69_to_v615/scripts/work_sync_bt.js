const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const MIL=39.3701;
try{
  let pcbs=null; for(let i=0;i<25;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  out.imp=await eda.pcb_Document.importChanges(undefined, true);
  await sleep(2000);
  let comps=await eda.pcb_PrimitiveComponent.getAll();
  const b1=comps.find(c=>c.getState_Designator()==='BT1'), b2=comps.find(c=>c.getState_Designator()==='BT2');
  out.found=[b1?[b1.getState_X(),b1.getState_Y(),b1.getState_Rotation(),b1.getState_Layer()]:null, b2?[b2.getState_X(),b2.getState_Y(),b2.getState_Rotation(),b2.getState_Layer()]:null];
  if(b1) await eda.pcb_PrimitiveComponent.modify(b1.getState_PrimitiveId(), {x: 500+33.5*MIL, y: -78.3*MIL, rotation: 0, layer: 1});
  if(b2) await eda.pcb_PrimitiveComponent.modify(b2.getState_PrimitiveId(), {x: 500+27.5*MIL, y: -78.3*MIL, rotation: 0, layer: 1});
  await sleep(500);
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,120); }
  await sleep(1200);
  out.save=await eda.pcb_Document.save();
  await sleep(600);
  out.n=comps.length;
  try{ const d=await eda.pcb_Drc.checkDetailed(); out.drc={total:d.totalCount,by:(d.violations||[]).reduce((o,x)=>{const k=x.errorType+' / '+x.ruleName;o[k]=(o[k]||0)+1;return o;},{})};
    out.v=(d.violations||[]).slice(0,12).map(x=>[x.errorType,x.obj1Type,x.obj2Type,x.position,x.minDistance,x.clearance]); }catch(e){ out.drcErr=String(e&&e.message||e).slice(0,120); }
}catch(e){out.err=String(e&&e.stack?e.stack:e).slice(0,250);}
return JSON.stringify(out);
