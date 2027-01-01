const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const DEL=['11b19121d38236f7','c18a4ccaa9674651','a6e5d0808e292434','c078c1da202fb3d6','366df3fa6616bbf2','169cbe00a640d49d','1e632a30cdcaf042','673c4394c7b989be','f6d51d85b09bc5b0','bb3b24d16db07bb2','d74d317aaaa7f6a2'];
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let dl=0,dv=0;
  for(const id of DEL){
    let ok=false;
    try{ const r=await eda.pcb_PrimitiveLine.delete(id); ok=true; dl++; }catch(e){}
    if(!ok){ try{ const r=await eda.pcb_PrimitiveVia.delete(id); dv++; }catch(e){ out.miss=(out.miss||[]).concat(id); } }
  }
  out.del={lines:dl,vias:dv,miss:out.miss||[]};
  await sleep(500);
  try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,80); }
  await sleep(1500);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
