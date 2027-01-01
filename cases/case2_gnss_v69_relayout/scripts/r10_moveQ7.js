const out={log:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  let dl=0,dv=0;
  for(const l of await eda.pcb_PrimitiveLine.getAll()){
    const id=l.getState_PrimitiveId(), net=l.getState_Net();
    if(net==='4G_RST_ESP' || id==='777f91a3ed1c0b84' || id==='878ab2a93d6795c6'){ try{ await eda.pcb_PrimitiveLine.delete(id); dl++; }catch(e){} }
  }
  for(const v of await eda.pcb_PrimitiveVia.getAll()){
    const net=v.getState_Net(); const u=-v.getState_Y()/S, vv=36.1-(v.getState_X()-500)/S;
    if(net==='4G_RST_ESP' || (net==='3V3' && Math.abs(u-67.38)<0.1 && Math.abs(vv-15.3)<0.1)){ try{ await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId()); dv++; }catch(e){} }
  }
  out.log.push(['del',dl,dv]);
  const comps=await eda.pcb_PrimitiveComponent.getAll(); const q7=comps.find(c=>c.getState_Designator()==='Q7');
  const x=Math.round((500+(36.1-14.75)*S)*100)/100, y=Math.round(-64.25*S*100)/100;
  try{ await eda.pcb_PrimitiveComponent.modify(q7.getState_PrimitiveId(),{x:x,y:y,rotation:90}); out.log.push(['moveQ7',x,y]); }catch(e){ out.log.push(['moveERR',String(e&&e.message||e).slice(0,80)]); }
  await sleep(600);
  try{ await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); }catch(e){}
  await sleep(1200); out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
