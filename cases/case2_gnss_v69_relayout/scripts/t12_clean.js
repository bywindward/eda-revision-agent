const out={passes:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  if(!pcbs||!pcbs.length) return JSON.stringify({noPcb:true});
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  for(let pass=0; pass<4; pass++){
    const ls=await eda.pcb_PrimitiveLine.getAll(); const vs=await eda.pcb_PrimitiveVia.getAll(); const ps=await eda.pcb_PrimitivePour.getAll();
    out.passes.push({before:[ls.length,vs.length,ps.length]});
    if(!ls.length && !vs.length && !ps.length) break;
    for(const l of ls){ try{ await eda.pcb_PrimitiveLine.delete(l.getState_PrimitiveId()); }catch(e){} }
    for(const v of vs){ try{ await eda.pcb_PrimitiveVia.delete(v.getState_PrimitiveId()); }catch(e){} }
    for(const p of ps){ try{ await eda.pcb_PrimitivePour.delete(p.getState_PrimitiveId()); }catch(e){} }
    await sleep(1500);
  }
  out.left={lines:(await eda.pcb_PrimitiveLine.getAll()).length,vias:(await eda.pcb_PrimitiveVia.getAll()).length,pours:(await eda.pcb_PrimitivePour.getAll()).length,poured:(await eda.pcb_PrimitivePoured.getAll()).length};
  out.save=await eda.pcb_Document.save(); await sleep(800);
  try{ const f=await eda.pcb_ManufactureData.getDsnFile('AutoRoute_DSN'); out.dsnSaved=await eda.sys_FileSystem.saveFileToFileSystem('C:/Users/Administrator/WorkBuddy/PCB/GNSS_Board/_lab/eda/t12_raw.dsn', f); }catch(e){ out.dsnErr=String(e&&e.message||e).slice(0,120); }
  try{ const d=await eda.pcb_Drc.checkDetailed(); out.drcTotal=d.totalCount; const byk={}; for(const v of (d.violations||[])){ const k=v.errorType+' / '+v.ruleName; byk[k]=(byk[k]||0)+1; } out.drcBy=byk; }catch(e){ out.drcErr=String(e&&e.message||e).slice(0,120); }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
