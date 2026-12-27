const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const T=[["U12", 909.449, -236.221, 0], ["U13", 1389.764, -2433.072, 180], ["C35", 909.449, -163.386, 180], ["C36", 994.095, -236.221, 90], ["C37", 1379.922, -2316.93, 90], ["C38", 1311.024, -2464.568, 90]];
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const res=[];
  for(const [ref,X,Y,rot] of T){ const c=by[ref]; if(!c){ res.push([ref,'missing']); continue; }
    try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:X,y:Y,rotation:rot}); res.push([ref,'ok']); }catch(e){ res.push([ref,String(e&&e.message||e).slice(0,80)]); } }
  out.res=res; await sleep(800);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
