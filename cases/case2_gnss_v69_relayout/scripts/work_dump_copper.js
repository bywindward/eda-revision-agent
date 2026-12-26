const out={pads:[],lines:[],vias:[],comps:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const S=39.3701;
try{
  let pcbs=null; for(let i=0;i<25;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500);
  const comps=await eda.pcb_PrimitiveComponent.getAll(); const cmap={};
  for(const c of comps){ const d=c.getState_Designator(); cmap[c.getState_PrimitiveId()]=d; out.comps.push([d, Math.round((36.1-(c.getState_X()-500)/S)*100)/100, Math.round(-c.getState_Y()/S*100)/100, c.getState_Rotation(), c.getState_Layer(), (function(){try{return c.getState_Footprint().name}catch(e){return ''}})()]); }
  for(const p of await eda.pcb_PrimitivePad.getAll()){ const id=String(p.getState_PrimitiveId()); let owner=null; for(const cid in cmap){ if(id.startsWith(cid)){owner=cmap[cid];break;} }
    out.pads.push({ref:owner,num:String(p.getState_PadNumber()),net:p.getState_Net()||'',u:Math.round(-p.getState_Y()/S*100)/100,v:Math.round((36.1-(p.getState_X()-500)/S)*100)/100,pad:p.getState_Pad(),rot:p.getState_Rotation()});
  }
  for(const l of await eda.pcb_PrimitiveLine.getAll()){ out.lines.push({id:l.getState_PrimitiveId(),net:l.getState_Net(),lay:l.getState_Layer(),w:l.getState_LineWidth(),u1:Math.round(-l.getState_StartY()/S*100)/100,v1:Math.round((36.1-(l.getState_StartX()-500)/S)*100)/100,u2:Math.round(-l.getState_EndY()/S*100)/100,v2:Math.round((36.1-(l.getState_EndX()-500)/S)*100)/100}); }
  for(const v of await eda.pcb_PrimitiveVia.getAll()){ out.vias.push({id:v.getState_PrimitiveId(),net:v.getState_Net(),u:Math.round(-v.getState_Y()/S*100)/100,v:Math.round((36.1-(v.getState_X()-500)/S)*100)/100,d:v.getState_Diameter(),h:v.getState_HoleDiameter()}); }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
