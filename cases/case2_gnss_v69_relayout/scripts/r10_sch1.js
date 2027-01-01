const out={res:[],w:[],err:null}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const PROJ='5d42fc0b4791eb7d611508f33c7b7b90b45789a5c7b2bca6a20bade802071ff0';
const LIB='0819f05c4eef4c71ace90d822a990e87';
try{
  let pages=null; for(let i=0;i<40;i++){ try{pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();}catch(e){} if(pages&&pages.length)break; await sleep(1000);}
  const pg=pages.find(p=>p.name==='P2');
  await eda.dmt_EditorControl.openDocument(pg.uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(pg.uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(pg.uuid);}catch(e){} await sleep(1200);
  // 1) LED4 pin4 (103,611) wire id 200b49793716 net 3V3 -> VSYS
  for(const [wid,line] of [['200b49793716',[91,611,103,611]],['653ad2689c99',[1068,600,1080,600]]]){
    try{ const r=await eda.sch_PrimitiveWire.delete(wid); out.w.push('del '+wid+' '+r); }catch(e){ out.w.push('delERR '+wid+' '+String(e&&e.message||e).slice(0,60)); }
    await sleep(300);
    try{ const r=await eda.sch_PrimitiveWire.create(line,'VSYS',null,null,null); out.w.push('addVSYS '+JSON.stringify(line)+' '+String(r&&r.getState_PrimitiveId?r.getState_PrimitiveId():r)); }catch(e){ out.w.push('addERR '+String(e&&e.message||e).slice(0,80)); }
    await sleep(300);
  }
  // 2) add Q7/Q8 2N7002 from system lib
  for(const [des,x,y] of [['Q7',640,300],['Q8',640,362]]){
    try{
      const r=await eda.sch_SourcePrimitiveComponent.add({projectId:PROJ, schematicName:'Schematic1', pageName:'P2', libraryUuid:LIB, name:'2N7002_C8545', x:x, y:y, designator:des, rotation:0});
      out.res.push([des,JSON.stringify(r).slice(0,300)]);
    }catch(e){ out.res.push([des,'ERR '+String(e&&e.message||e).slice(0,120)]); }
    await sleep(500);
  }
  await sleep(1000);
  try{ out.save=await eda.sch_Document.save(); }catch(e){ out.saveErr=String(e&&e.message||e).slice(0,80); }
  await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
