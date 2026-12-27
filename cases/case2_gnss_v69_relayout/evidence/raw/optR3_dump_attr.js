const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const S=39.3701; const uv=(X,Y)=>({u:Math.round(-Y/S*100)/100, v:Math.round((36.1-(X-500)/S)*100)/100});
  out.comps=[];
  const comps=await eda.pcb_PrimitiveComponent.getAll();
  for(const c of comps){
    let at=[]; try{ at=await eda.pcb_PrimitiveAttribute.getAll(c.getState_PrimitiveId()); }catch(e){}
    let des=null; for(const a of at){ if(a.getState_Key()==='Designator'){ const p=uv(a.getState_X(), a.getState_Y()); des={x:a.getState_X(), y:a.getState_Y(), u:p.u, v:p.v, rot:a.getState_Rotation()}; } }
    const p=uv(c.getState_X(), c.getState_Y());
    out.comps.push({ref:c.getState_Designator(), u:p.u, v:p.v, X:c.getState_X(), Y:c.getState_Y(), rot:c.getState_Rotation(), layer:c.getState_Layer(), des:des});
  }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
