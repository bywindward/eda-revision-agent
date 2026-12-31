const DEL=["5f21373cdc311e27", "6b8906d35b148e6f", "9fac7f60a4f6032d"];
const MV=[["R11",681.102,-1791.34,180]];
const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let nd=0; for(const id of DEL){ try{ await eda.pcb_PrimitiveLine.delete(id); nd++; }catch(e){} }
  out.deleted=nd;
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  out.moved=[]; for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){out.moved.push(ref+' missing');continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); out.moved.push(ref+' ok'); }catch(e){ out.moved.push(ref+':ERR'); } }
  await sleep(600); out.save=await eda.pcb_Document.save(); await sleep(1200);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
