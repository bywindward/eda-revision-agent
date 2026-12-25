const out={viasCreated:[],linesCreated:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const MIL=39.3701;
const V=[[13.751,10.0],[12.6,8.999],[23.86,52.499],[23.883,53.199],[3.75,38.75],[9.25,42.0]];
const L=[[2,5.801,39.2,3.75,38.75],[2,9.299,39.2,9.25,42.0]];
try{
  let pcbs=null; for(let i=0;i<25;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  for(const [x,y] of V){ try{ const r=await eda.pcb_PrimitiveVia.create('GND', 500+x*MIL, -y*MIL, 11.811, 23.622); out.viasCreated.push([x,y,r&&r.getState_PrimitiveId?r.getState_PrimitiveId():null]); }catch(e){ out.viasCreated.push([x,y,'ERR '+String(e&&e.message||e).slice(0,80)]); } }
  for(const [lay,x1,y1,x2,y2] of L){ try{ const r=await eda.pcb_PrimitiveLine.create('GND', lay, 500+x1*MIL, -y1*MIL, 500+x2*MIL, -y2*MIL, 7.87, false); out.linesCreated.push([x1,y1,x2,y2,r&&r.getState_PrimitiveId?r.getState_PrimitiveId():null]); }catch(e){ out.linesCreated.push([x1,y1,'ERR '+String(e&&e.message||e).slice(0,80)]); } }
  await sleep(500);
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,120); }
  await sleep(1200);
  out.save=await eda.pcb_Document.save();
  await sleep(600);
  try{ const d=await eda.pcb_Drc.checkDetailed(); out.drc={total:d.totalCount,by:(d.violations||[]).reduce((o,x)=>{const k=x.errorType+' / '+x.ruleName;o[k]=(o[k]||0)+1;return o;},{})};
    out.v=(d.violations||[]).map(x=>[x.errorType,x.obj1Type,x.obj2Type,x.position,x.minDistance,x.clearance]); }catch(e){ out.drcErr=String(e&&e.message||e).slice(0,120); }
}catch(e){out.err=String(e&&e.stack?e.stack:e).slice(0,250);}
return JSON.stringify(out);
