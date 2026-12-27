const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const T=[["C23", 1783.465, -889.764, 180], ["C10", 1748.032, -905.512, 180], ["C9", 1685.04, -1098.426, 180], ["C11", 1685.04, -1149.607, 180]];
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const res=[];
  for(const [ref,X,Y,rot] of T){ const c=by[ref]; if(!c){ res.push([ref,'missing']); continue; }
    try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:X,y:Y,rotation:rot}); res.push([ref,'ok']); }catch(e){ res.push([ref,String(e&&e.message||e).slice(0,80)]); } }
  out.res=res; await sleep(800);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
