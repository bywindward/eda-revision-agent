const out={changed:[],fail:[],n:0}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const comps=await eda.pcb_PrimitiveComponent.getAll(); const rot={};
  for(const c of comps){ try{ rot[c.getState_Designator()]=Math.round(c.getState_Rotation()); }catch(e){} }
  out.comps=Object.keys(rot).length;
  const attrs=await eda.pcb_PrimitiveAttribute.getAll();
  out.attrs=attrs.length;
  for(const a of attrs){
    let key=null,val=null,id=null,old=null;
    try{ key=a.getState_Key(); }catch(e){}
    try{ val=a.getState_Value(); }catch(e){}
    try{ id=a.getState_PrimitiveId(); }catch(e){}
    if(key!=='Designator' || !(val in rot)) continue;
    out.n++;
    try{ old=Math.round(a.getState_Rotation()); }catch(e){}
    if(old===rot[val]) continue;
    try{ await eda.pcb_PrimitiveAttribute.modify(id,{rotation:rot[val]}); out.changed.push([val,old,rot[val]]); }
    catch(e){ out.fail.push([val,String(e&&e.message||e).slice(0,60)]); }
  }
  await sleep(500); out.save=await eda.pcb_Document.save(); await sleep(1000);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
