const out={w:[],net:null}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function openPg(name){
  let pages=null; for(let i=0;i<40;i++){ try{pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();}catch(e){} if(pages&&pages.length)break; await sleep(1000);}
  const pg=pages.find(p=>p.name===name);
  await eda.dmt_EditorControl.openDocument(pg.uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(pg.uuid);}catch(e){} await sleep(1200);
  return pg;
}
try{
  await openPg('P2');
  const W2=[
    [[91,611,103,611],'VSYS'], [[1068,600,1080,600],'VSYS'],
    [[620,300,606,300],'3V3'], [[650,320,650,334],'4G_RESET'], [[650,280,650,266],'4G_RST_ESP'],
    [[620,362,606,362],'3V3'], [[650,382,650,396],'4G_BOOT'], [[650,342,650,330],'4G_BOOT_ESP'],
  ];
  for(const [line,net] of W2){
    try{ const r=await eda.sch_PrimitiveWire.create(line,net,null,null,null); out.w.push(['P2',line,net,String(r&&r.getState_PrimitiveId?r.getState_PrimitiveId():JSON.stringify(r)).slice(0,40)]); }catch(e){ out.w.push(['P2ERR',line,net,String(e&&e.message||e).slice(0,80)]); }
    await sleep(250);
  }
  await sleep(400); try{ await eda.sch_Document.save(); }catch(e){}
  await sleep(800);
  await openPg('P1');
  const W1=[[[235,710,247,710],'4G_RST_ESP'],[[235,730,247,730],'4G_BOOT_ESP']];
  for(const [line,net] of W1){
    try{ const r=await eda.sch_PrimitiveWire.create(line,net,null,null,null); out.w.push(['P1',line,net,String(r&&r.getState_PrimitiveId?r.getState_PrimitiveId():JSON.stringify(r)).slice(0,40)]); }catch(e){ out.w.push(['P1ERR',line,net,String(e&&e.message||e).slice(0,80)]); }
    await sleep(250);
  }
  await sleep(500); try{ out.save=await eda.sch_Document.save(); }catch(e){}
  await sleep(1500);
  try{ out.net=await eda.sch_Netlist.getNetlist('Protel2'); }catch(e){ out.netErr=String(e&&e.message||e).slice(0,120); }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
