const DEL=["a50280f5e499bbc9", "c9b3d89aac387a10", "3ae75e13a15255e3", "504010e4612dc2c3", "ac7bec2b5fc26d38", "8f3b20f798c35d8d", "959ec301eb6ed503", "19b242efdbffa23e", "704692e89e3e078d", "1f9ffa223fa22c6f", "f3b399b17a9712a2", "7220701027902ec5", "4f97a552e0059651", "0166686ba3fcc7ff", "3e3fa4031b32e246", "3f3af89e654385f4", "08758e13c1f28f6f", "612882d418413757"];
const MV=[["U4",1035.433,-413.386,90]];
const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let nd=0,ndv=0;
  for(const id of DEL){ try{ await eda.pcb_PrimitiveLine.delete(id); nd++; }catch(e){} try{ await eda.pcb_PrimitiveVia.delete(id); ndv++; }catch(e){} }
  out.deleted={lines:nd,vias:ndv};
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  out.moved=[]; for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){out.moved.push(ref+' missing');continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); out.moved.push(ref+' ok'); }catch(e){ out.moved.push(ref+':ERR'); } }
  await sleep(600); out.save=await eda.pcb_Document.save(); await sleep(1200);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
