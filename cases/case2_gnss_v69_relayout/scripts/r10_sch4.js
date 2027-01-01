const out={log:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pages=null; for(let i=0;i<40;i++){ try{pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();}catch(e){} if(pages&&pages.length)break; await sleep(1000);}
  const pg=pages.find(p=>p.name==='P2');
  await eda.dmt_EditorControl.openDocument(pg.uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(pg.uuid);}catch(e){} await sleep(1500);
  // delete merged wire + old Q8 G/D wires (by geometry)
  const ws=await eda.sch_PrimitiveWire.getAll();
  for(const w of ws){
    const L=w.getState_Line(); if(!L) continue;
    const key=L.join(',');
    const del=(key==='650,320,650,342'||key==='650,396,650,382'||key==='620,362,606,362'||key==='606,362,620,362'||key==='650,382,650,396'||key==='606,300,620,300');
    if(del){ const r=await eda.sch_PrimitiveWire.delete(w.getState_PrimitiveId()); out.log.push('delW '+key+' '+r); await sleep(250); }
  }
  // move Q8
  const comps=await eda.sch_PrimitiveComponent.getAll();
  let q8=comps.find(c=>c.getState_Designator()==='Q8');
  try{ const r=await eda.sch_PrimitiveComponent.modify(q8.getState_PrimitiveId(),{x:680,y:340}); out.log.push('moveQ8 '+r+' x='+q8.getState_X()); }catch(e){ out.log.push('moveQ8ERR '+String(e&&e.message||e).slice(0,80)); }
  await sleep(600);
  const W2=[[[650,320,650,332],'4G_RESET'],[[620,300,606,300],'3V3'],[[660,340,646,340],'3V3'],[[690,320,690,306],'4G_BOOT_ESP'],[[690,360,690,374],'4G_BOOT']];
  for(const [line,net] of W2){
    try{ const r=await eda.sch_PrimitiveWire.create(line,net,null,null,null); out.log.push('add '+JSON.stringify(line)+' '+net+' '+String(r&&r.getState_PrimitiveId?r.getState_PrimitiveId():r).slice(0,30)); }catch(e){ out.log.push('addERR '+JSON.stringify(line)+' '+String(e&&e.message||e).slice(0,80)); }
    await sleep(250);
  }
  await sleep(500); out.save=await eda.sch_Document.save(); await sleep(1500);
  out.net=await eda.sch_Netlist.getNetlist('Protel2');
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
