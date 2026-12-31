const MV=[["J5", 877.953, -2393.702, 270], ["R33", 818.898, -2834.647, 90]];
const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  out.res=[]; for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){out.res.push(ref+' missing');continue;} const o={x:Math.round(c.getState_X()),y:Math.round(c.getState_Y()),rot:Math.round(c.getState_Rotation())};
    try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); out.res.push(ref+' ok from '+JSON.stringify(o)); }catch(e){ out.res.push(ref+':ERR '+String(e&&e.message||e).slice(0,60)); } }
  await sleep(800); out.save=await eda.pcb_Document.save(); await sleep(1800);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);