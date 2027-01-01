const MV=[["J2", 1818.898, -354.331], ["U13", 700.788, -196.851], ["C37", 732.284, -314.961], ["C38", 669.291, -314.961]]; const out={res:[],miss:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  for(const [ref,x,y] of MV){ const c=by[ref]; if(!c){out.miss.push(ref);continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y}); out.res.push(ref); }catch(e){ out.miss.push(ref+':ERR'); } }
  await sleep(800); out.save=await eda.pcb_Document.save(); await sleep(1200);
}catch(e){ out.err=String(e).slice(0,200); }
return JSON.stringify(out);