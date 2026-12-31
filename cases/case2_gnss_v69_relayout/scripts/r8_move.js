const MV=[["SW1", 681.102, -2578.742, 90], ["C9", 1854.331, -1314.961, 270], ["C10", 1854.331, -1421.261, 270], ["C11", 1854.331, -1535.434, 270], ["C25", 1854.331, -1645.67, 270], ["C35", 1854.331, -826.772, 270], ["C36", 1854.331, -952.756, 90], ["C30", 1464.567, -1988.584, 180]];
const out={res:[],miss:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){out.miss.push(ref);continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); out.res.push(ref); }catch(e){ out.miss.push(ref+':ERR '+String(e&&e.message||e).slice(0,50)); } }
  await sleep(800); out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);