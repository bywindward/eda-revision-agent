const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<40;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const pcb=pcbs[0]; out.pcbUuid=pcb.uuid;
  const tab=await eda.dmt_EditorControl.openDocument(pcb.uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcb.uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcb.uuid);}catch(e){} await sleep(1500);
  out.pcb = await eda.pcb_Net.getNetlist('Protel2');
  let pages=null; for(let i=0;i<30;i++){ try{pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();}catch(e){} if(pages&&pages.length)break; await sleep(1000);}
  out.pages = pages? pages.map(p=>[p.name,p.uuid]) : null;
  if(pages&&pages.length){
    const pg=pages[0];
    await eda.dmt_EditorControl.openDocument(pg.uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(pg.uuid);}catch(e){} await sleep(2500);
    out.sch = await eda.sch_Netlist.getNetlist('Protel2');
  }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
