const out={w:[],q:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pages=null; for(let i=0;i<40;i++){ try{pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();}catch(e){} if(pages&&pages.length)break; await sleep(1000);}
  const pg=pages.find(p=>p.name==='P2');
  await eda.dmt_EditorControl.openDocument(pg.uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(pg.uuid);}catch(e){} await sleep(1500);
  const ws=await eda.sch_PrimitiveWire.getAll();
  for(const w of ws){
    const L=w.getState_Line(); if(!L) continue;
    const near=(L[0]===91&&L[1]===611)||(L[2]===91&&L[3]===611)||(L[0]===1068&&L[1]===600)||(L[2]===1068&&L[3]===600);
    if(near){
      const n=w.getState_Net?w.getState_Net():'';
      out.w.push([w.getState_PrimitiveId(),n,L]);
      if(n==='3V3'){ try{ const r=await eda.sch_PrimitiveWire.delete(w.getState_PrimitiveId()); out.w.push('DEL '+r); }catch(e){ out.w.push('DELERR '+String(e).slice(0,60)); } await sleep(400); }
    }
  }
  const comps=await eda.sch_PrimitiveComponent.getAll();
  for(const c of comps){
    const d=c.getState_Designator();
    if(d==='Q7'||d==='Q8'||d==='LED4'||d==='C39'||d==='R45'||d==='R46'){
      const ps=await eda.sch_PrimitiveComponent.getAllPinsByPrimitiveId(c.getState_PrimitiveId());
      out.q.push({ref:d,x:c.getState_X(),y:c.getState_Y(),rot:c.getState_Rotation(),id:c.getState_PrimitiveId(),pins:ps.map(p=>({n:String(p.pinNumber),name:p.pinName,x:p.x,y:p.y}))});
    }
  }
  await sleep(500);
  out.save=await eda.sch_Document.save(); await sleep(800);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
