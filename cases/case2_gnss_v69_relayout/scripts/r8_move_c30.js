const MV=[["C30",1456.693000,-2015.749000,180]]; const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const c=by.C30; await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:1456.693000,y:-2015.749000,rotation:180});
  await sleep(600); out.save=await eda.pcb_Document.save(); await sleep(1200);
}catch(e){ out.err=String(e).slice(0,200); }
return JSON.stringify(out);