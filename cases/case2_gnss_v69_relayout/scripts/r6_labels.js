const SET={"J5": [897.64, -2007.88, -90], "R33": [732.28, -2834.65, 90], "TP10": [602.36, -2858.27, 90]};
const out={done:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const attrs=await eda.pcb_PrimitiveAttribute.getAll();
  for(const a of attrs){ let k=null,v=null,id=null; try{k=a.getState_Key();}catch(e){} try{v=a.getState_Value();}catch(e){} try{id=a.getState_PrimitiveId();}catch(e){}
    if(k==='Designator' && SET[v]){ const [x,y,rot]=SET[v]; try{ await eda.pcb_PrimitiveAttribute.modify(id,{x:x,y:y,rotation:rot}); out.done.push(v); }catch(e){ out.done.push(v+':ERR '+String(e&&e.message||e).slice(0,40)); } } }
  await sleep(400); out.save=await eda.pcb_Document.save(); await sleep(800);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);