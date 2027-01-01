const out={log:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  const comps=await eda.pcb_PrimitiveComponent.getAll(); const cmap={}; for(const c of comps) cmap[String(c.getState_PrimitiveId())]=c.getState_Designator();
  const want={'U1':{'33':'4G_RST_ESP','35':'4G_BOOT_ESP'}};
  const pads=await eda.pcb_PrimitivePad.getAll();
  for(const p of pads){
    const id=String(p.getState_PrimitiveId()); let ref=null; for(const cid in cmap){ if(id.startsWith(cid)){ref=cmap[cid];break;} }
    if(!ref||!want[ref]) continue;
    const num=String(p.getState_PadNumber()); const nn=want[ref][num]; if(!nn) continue;
    try{ const r=await eda.pcb_PrimitivePad.modify(id,{net:nn}); out.log.push([ref+'.'+num,p.getState_Net(),'->',nn]); }catch(e){ out.log.push(['ERR',ref+'.'+num,String(e&&e.message||e).slice(0,80)]); }
    await sleep(100);
  }
  await sleep(500); out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
