const out={viol:[],nc:[],by:{}}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const S=39.3701;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const lm={}; for(const l of await eda.pcb_PrimitiveLine.getAll()){ const x1=l.getState_StartX(),y1=l.getState_StartY(),x2=l.getState_EndX(),y2=l.getState_EndY(); lm[l.getState_PrimitiveId()]={id:l.getState_PrimitiveId(),net:l.getState_Net(),lay:l.getState_Layer(),w:l.getState_LineWidth(),u1:Math.round(-y1/S*100)/100,v1:Math.round((36.1-(x1-500)/S)*100)/100,u2:Math.round(-y2/S*100)/100,v2:Math.round((36.1-(x2-500)/S)*100)/100}; }
  const vm={}; for(const v of await eda.pcb_PrimitiveVia.getAll()){ vm[v.getState_PrimitiveId()]={id:v.getState_PrimitiveId(),net:v.getState_Net(),u:Math.round(-v.getState_Y()/S*100)/100,v:Math.round((36.1-(v.getState_X()-500)/S)*100)/100,d:v.getState_Diameter(),h:v.getState_HoleDiameter()}; }
  const cmap={}; for(const c of await eda.pcb_PrimitiveComponent.getAll()) cmap[c.getState_PrimitiveId()]=c.getState_Designator();
  const pm={}; for(const p of await eda.pcb_PrimitivePad.getAll()){ const id=String(p.getState_PrimitiveId()); let own=null; for(const cid in cmap){ if(id.startsWith(cid)){own=cmap[cid];break;} } pm[id]={ref:own,num:String(p.getState_PadNumber()),net:p.getState_Net()||'',u:Math.round(-p.getState_Y()/S*100)/100,v:Math.round((36.1-(p.getState_X()-500)/S)*100)/100,pad:p.getState_Pad()}; }
  const res=(id)=>{ id=String(id); for(const k in lm){ if(id.indexOf(k)>=0 || k===id) return {t:'L',...lm[k]}; } for(const k in vm){ if(k.length>4 && id.indexOf(k)>=0) return {t:'V',...vm[k]}; } for(const k in pm){ if(id.indexOf(k)>=0) return {t:'P',...pm[k]}; } return {raw:id}; };
  const d=await eda.pcb_Drc.checkDetailed(); out.total=d.totalCount; out.state=d.state;
  for(const v of (d.violations||[])){
    const k=v.errorType+' / '+v.ruleName; out.by[k]=(out.by[k]||0)+1;
    const rec={et:v.errorType,rn:v.ruleName,t1:v.obj1Type,t2:v.obj2Type,md:Math.round(v.minDistance*0.254*1000)/1000,pos:v.position?[Math.round(v.position.x*10)/10,Math.round(v.position.y*10)/10]:null,lay:v.layerIds};
    if(v.errorType.indexOf('No Connection')>=0){ rec.a=res(v.obj1); rec.b=res(v.obj2); out.nc.push(rec); }
    else { rec.a=res(v.obj1); rec.b=res(v.obj2); out.viol.push(rec); }
  }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
