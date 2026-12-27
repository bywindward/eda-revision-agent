const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const comps=await eda.pcb_PrimitiveComponent.getAll(); const by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const ch=[];
  // TP1..TP7: v +0.6mm => EDA X - 0.6*S ; restore u to original (pad.u - 0.55)
  const padU=[4.6,6.6,8.6,10.6,12.6,14.6,16.6];
  for(let k=1;k<=7;k++){
    const c=by['TP'+k]; const ats=await eda.pcb_PrimitiveAttribute.getAll(c.getState_PrimitiveId()); const da=ats.find(a=>a.getState_Key()==='Designator');
    const nx=Math.round((683.071-0.6*S)*1000)/1000, ny=Math.round(-(padU[k-1]-0.55)*S*1000)/1000;
    await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{x:nx,y:ny}); ch.push(['TP'+k,nx,ny]);
  }
  // L2 designator back inside board
  { const c=by['L2']; const ats=await eda.pcb_PrimitiveAttribute.getAll(c.getState_PrimitiveId()); const da=ats.find(a=>a.getState_Key()==='Designator');
    const u=15.9, v=1.35; const nx=Math.round((500+(36.1-v)*S)*1000)/1000, ny=Math.round(-u*S*1000)/1000;
    await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{x:nx,y:ny}); ch.push(['L2',nx,ny]); }
  out.ch=ch; await sleep(600);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
