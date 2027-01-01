const MV=[["J2", 1814.961, -118.11], ["U8", 1539.371, -2322.836], ["J5", 836.614, -1992.127], ["U7", 1330.709, -2204.726], ["C30", 1330.709, -2102.363], ["R12", 1212.599, -2102.363], ["R13", 1212.599, -2204.726], ["U13", 1559.056, -216.536], ["C37", 1559.056, -346.457], ["C38", 1496.064, -346.457]];
const out={res:[],miss:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  for(const [ref,x,y] of MV){ const c=by[ref]; if(!c){out.miss.push(ref);continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y}); out.res.push(ref); }catch(e){ out.miss.push(ref+':ERR '+String(e&&e.message||e).slice(0,50)); } }
  await sleep(800); out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);