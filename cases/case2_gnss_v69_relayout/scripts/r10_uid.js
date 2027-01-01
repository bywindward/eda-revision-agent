const out={log:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  const comps=await eda.pcb_PrimitiveComponent.getAll();
  for(const [des,uid] of [['Q7','gge133'],['Q8','gge134']]){
    const c=comps.find(x=>x.getState_Designator()===des); if(!c){ out.log.push([des,'missing']); continue; }
    try{ const r=await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{uniqueId:uid}); out.log.push([des,'uid->',uid,String(r&&r.primitiveId?r.primitiveId:'').slice(0,16)]); }catch(e){ out.log.push([des,'ERR',String(e&&e.message||e).slice(0,100)]); }
    await sleep(300);
  }
  await sleep(500); out.save=await eda.pcb_Document.save(); await sleep(1500);
  const d=await eda.pcb_Drc.checkDetailed(); out.drcTotal=d.totalCount; out.drcBy={}; for(const v of (d.violations||[])){ const k=v.errorType+' / '+v.ruleName; out.drcBy[k]=(out.drcBy[k]||0)+1; }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
