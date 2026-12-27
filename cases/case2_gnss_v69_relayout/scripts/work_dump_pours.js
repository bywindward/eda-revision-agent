const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const ps=await eda.pcb_PrimitivePour.getAll();
  out.n=ps.length; out.pours=[];
  for(const p of ps){ let o={}; try{ o.net=p.getState_Net?p.getState_Net():null; }catch(e){o.e1=String(e).slice(0,50);} 
    try{ o.keys=Object.keys(p).slice(0,12); }catch(e){}
    try{ o.id=p.getState_PrimitiveId?p.getState_PrimitiveId():null; }catch(e){}
    try{ o.layer=p.getState_Layer?p.getState_Layer():null; }catch(e){}
    out.pours.push(o); }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
