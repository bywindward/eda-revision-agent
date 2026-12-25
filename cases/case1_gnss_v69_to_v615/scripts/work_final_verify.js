const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<25;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  out.rule=await eda.pcb_Drc.getCurrentRuleConfigurationName();
  out.comps=(await eda.pcb_PrimitiveComponent.getAll()).length;
  out.pads=(await eda.pcb_PrimitivePad.getAll()).length;
  out.lines=(await eda.pcb_PrimitiveLine.getAll()).length;
  out.vias=(await eda.pcb_PrimitiveVia.getAll()).length;
  out.pours=(await eda.pcb_PrimitivePour.getAll()).length;
  const d=await eda.pcb_Drc.checkDetailed();
  out.drc={total:d.totalCount,by:(d.violations||[]).reduce((o,x)=>{const k=x.errorType+' / '+x.ruleName;o[k]=(o[k]||0)+1;return o;},{})};
  // bt & j5 pads
  const comps=await eda.pcb_PrimitiveComponent.getAll(); const cmap={}; for(const c of comps) cmap[c.getState_PrimitiveId()]=c.getState_Designator();
  const bt=[];
  for(const p of await eda.pcb_PrimitivePad.getAll()){ const id=String(p.getState_PrimitiveId()); let o=null; for(const cid in cmap){ if(id.startsWith(cid)){o=cmap[cid];break;} } if(o==='BT1'||o==='BT2'||o==='J5') bt.push([o,p.getState_PadNumber(),Math.round((p.getState_X()-500)/39.3701*100)/100,Math.round(-p.getState_Y()/39.3701*100)/100,JSON.stringify(p.getState_Pad()),p.getState_Net()]); }
  out.btj5=bt;
}catch(e){out.err=String(e&&e.stack?e.stack:e).slice(0,200);}
return JSON.stringify(out);
