const out={log:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701;
function E(u,v){ return [Math.round((500+(36.1-v)*S)*100)/100, Math.round(-u*S*100)/100]; }
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  const by=await eda.lib_Device.getByLcscIds(['C8545']); const dev=by[0];
  // create Q7, Q8 on bottom layer
  const specs=[['Q8',66.75,12.75],['Q7',67.75,14.25]];
  const newIds={};
  for(const [des,u,v] of specs){
    const [x,y]=E(u,v);
    try{
      const c=await eda.pcb_PrimitiveComponent.create(dev, 2, x, y, 90);
      let id=c&&c.getState_PrimitiveId?c.getState_PrimitiveId():(c&&c.primitiveId?c.primitiveId:null);
      out.log.push([des,'create',String(id).slice(0,20),'origDes',c&&c.getState_Designator?c.getState_Designator():null]);
      newIds[des]=id;
      try{ const mr=await eda.pcb_PrimitiveComponent.modify(id,{designator:des}); out.log.push([des,'modifyDes',mr]); }catch(e){ out.log.push([des,'modErr',String(e&&e.message||e).slice(0,80)]); }
    }catch(e){ out.log.push([des,'createERR',String(e&&e.message||e).slice(0,120)]); }
    await sleep(500);
  }
  await sleep(500);
  // find pads & modify nets
  const comps=await eda.pcb_PrimitiveComponent.getAll();
  const cmap={}; for(const c of comps) cmap[String(c.getState_PrimitiveId())]=c.getState_Designator();
  const pads=await eda.pcb_PrimitivePad.getAll();
  const want={ 'Q8':{'1':'3V3','2':'4G_BOOT_ESP','3':'4G_BOOT'}, 'Q7':{'1':'3V3','2':'4G_RST_ESP','3':'4G_RESET'}, 'LED4':{'4':'VSYS'}, 'C39':{'1':'VSYS'} };
  for(const p of pads){
    const id=String(p.getState_PrimitiveId()); let ref=null; for(const cid in cmap){ if(id.startsWith(cid)){ref=cmap[cid];break;} }
    if(!ref||!want[ref]) continue;
    const num=String(p.getState_PadNumber());
    const nn=want[ref][num];
    if(!nn) continue;
    const cur=p.getState_Net();
    try{ const r=await eda.pcb_PrimitivePad.modify(id,{net:nn}); out.log.push([ref+'.'+num,'net',cur,'->',nn,r]); }catch(e){ out.log.push([ref+'.'+num,'netERR',cur,'->',nn,String(e&&e.message||e).slice(0,100)]); }
    await sleep(120);
  }
  await sleep(800);
  out.save=await eda.pcb_Document.save(); await sleep(2000);
  // verify pads after save
  const pads2=await eda.pcb_PrimitivePad.getAll();
  const chk=[];
  for(const p of pads2){ const id=String(p.getState_PrimitiveId()); let ref=null; for(const cid in cmap){ if(id.startsWith(cid)){ref=cmap[cid];break;} } if(ref&&want[ref]){ const num=String(p.getState_PadNumber()); if(want[ref][num]) chk.push([ref+'.'+num,p.getState_Net(),Math.round(p.getState_X()),Math.round(p.getState_Y())]); } }
  out.chk=chk;
  out.ncomps=comps.length;
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
