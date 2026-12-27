const E={"dels":["3d1a285ae201c6e1","fab6586fe025aaee","6cd306e9d5300430","f16a2cf160912b11"],"delv":[],"lines":[{"net":"SW_L2","lay":2,"u1":12.42,"v1":2.4,"u2":12.4,"v2":5.5,"w":20},{"net":"SW_L1","lay":2,"u1":14.79,"v1":2.4,"u2":14.9,"v2":4.5,"w":16},{"net":"IMU_CAP","lay":2,"u1":60.53,"v1":13.75,"u2":59.17,"v2":13.75,"w":10},{"net":"3V3","lay":2,"u1":63.08,"v1":16.0,"u2":63.15,"v2":16.25,"w":10}],"vias":[]}; const MV=[["L2", 1826.772, -535.433, 90], ["C37", 1379.922, -2299.214, 90], ["C38", 1291.339, -2464.568, 90]]; const TP_DY=23.622; const TP10=[657.48,-2706.694]; const out={logs:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701; const X=v=>500+(36.1-v)*S, Y=u=>-u*S;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  // 1) delete lines
  let nd=0; const derr=[]; for(const id of (E.dels||[])){ try{ if(await eda.pcb_PrimitiveLine.delete(id)) nd++; else derr.push(id); }catch(e){ derr.push(id); } }
  out.deleted={lines:nd,miss:derr};
  // 2) move comps
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const merr=[]; let nm=0;
  for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){ merr.push(ref+':missing'); continue; } try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); nm++; }catch(e){ merr.push(ref+':'+String(e&&e.message||e).slice(0,60)); } }
  out.moved=nm; out.merr=merr; await sleep(800);
  // 3) add lines
  let nl=0; const lerr=[]; for(const l of E.lines){ try{ await eda.pcb_PrimitiveLine.create(l.net, l.lay, X(l.v1), Y(l.u1), X(l.v2), Y(l.u2), l.w, false); nl++; }catch(e){ lerr.push([l.net,String(e&&e.message||e).slice(0,60)]); } }
  out.addLines=nl; out.lerr=lerr;
  // 4) TP designators
  comps=await eda.pcb_PrimitiveComponent.getAll(); by={}; for(const c of comps) by[c.getState_Designator()]=c;
  let na=0; const aerr=[];
  for(let k=1;k<=7;k++){ const ref='TP'+k; const c=by[ref]; if(!c){ aerr.push(ref+' missing'); continue; } let ats=[]; try{ ats=await eda.pcb_PrimitiveAttribute.getAll(c.getState_PrimitiveId()); }catch(e){}
    const da=ats.find(a=>a.getState_Key()==='Designator'); if(!da){ aerr.push(ref+' noattr'); continue; }
    try{ await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{y:Math.round((da.getState_Y()-TP_DY)*1000)/1000}); na++; }catch(e){ aerr.push(ref+':'+String(e&&e.message||e).slice(0,50)); } }
  { const c=by['TP10']; let ats=await eda.pcb_PrimitiveAttribute.getAll(c.getState_PrimitiveId()); const da=ats.find(a=>a.getState_Key()==='Designator');
    try{ await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{x:TP10[0], y:TP10[1]}); na++; }catch(e){ aerr.push('TP10:'+String(e&&e.message||e).slice(0,50)); } }
  out.attrs=na; out.aerr=aerr; await sleep(600);
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,120); }
  await sleep(2000);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
