const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  if(!pcbs||!pcbs.length) return JSON.stringify({noPcb:true});
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  const T=[["U1", 1484.253, -1299.213, 270], ["TP1", 716.536, -181.102, 90], ["TP2", 716.536, -259.843, 90], ["TP3", 716.536, -338.583, 90], ["TP4", 716.536, -417.323, 90], ["TP5", 716.536, -496.063, 90], ["TP6", 716.536, -574.803, 90], ["TP7", 716.536, -653.544, 90], ["LED1", 1283.465, -2779.529, 180], ["LED2", 1169.292, -2779.529, 180], ["LED3", 1055.118, -2779.529, 180], ["LED4", 937.008, -2763.781, 90], ["C39", 915.355, -2641.734, 90], ["U12", 779.528, -2244.096, 0], ["C37", 834.646, -2358.269, 90], ["C35", 779.528, -2358.269, 90], ["C36", 724.41, -2358.269, 90], ["U13", 779.528, -2519.686, 180], ["C38", 826.772, -2633.86, 90], ["J3", 787.402, -629.922, 180]]; const OVR=[["U1", 960.63, -1720.473, 270], ["LED4", 877.953, -2669.293, 90], ["C39", 1031.496, -2590.553, 90], ["TP1", 683.071, -159.449, 90], ["TP2", 683.071, -238.189, 90], ["TP3", 683.071, -316.929, 90], ["TP4", 683.071, -395.67, 90], ["TP5", 683.071, -474.41, 90], ["TP6", 683.071, -553.15, 90], ["TP7", 683.071, -631.89, 90]];
  const norm=r=>{ let a=Math.round((r%360+360)%360); if(a===360)a=0; return a; };
  // ---- 1) clear old traces/vias/pours ----
  const lIds=(await eda.pcb_PrimitiveLine.getAll()).map(l=>l.getState_PrimitiveId());
  let nl=0; for(const id of lIds){ try{ if(await eda.pcb_PrimitiveLine.delete(id)) nl++; }catch(e){} }
  const vIds=(await eda.pcb_PrimitiveVia.getAll()).map(v=>v.getState_PrimitiveId());
  let nv=0; for(const id of vIds){ try{ if(await eda.pcb_PrimitiveVia.delete(id)) nv++; }catch(e){} }
  const pIds=(await eda.pcb_PrimitivePour.getAll()).map(p=>p.getState_PrimitiveId());
  let np=0; for(const id of pIds){ try{ if(await eda.pcb_PrimitivePour.delete(id)) np++; }catch(e){} }
  out.del={lines:nl,vias:nv,pours:np};
  await sleep(600);
  // ---- 2) move components ----
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const errs=[]; let moved=0;
  for(const [ref,X,Y,rot] of T){ const c=by[ref]; if(!c){ errs.push([ref,'missing']); continue; }
    try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:X,y:Y,rotation:rot}); moved++; }catch(e){ errs.push([ref,String(e&&e.message||e).slice(0,80)]); } }
  out.moved=moved; out.moveErrs=errs;
  await sleep(800);
  // ---- 3) outline polyline -> 72.0 x 36.1 ----
  try{
    const pg=eda.pcb_MathPolygon.createPolygon(['R',500,0,1421.26,2834.65,0,0]);
    const pls=await eda.pcb_PrimitivePolyline.getAll(); const pl=pls.find(p=>p.getState_Layer()===11)||pls[0];
    await eda.pcb_PrimitivePolyline.modify(pl.getState_PrimitiveId(),{polygon:pg});
    out.poly=JSON.stringify((await eda.pcb_PrimitivePolyline.getAll())[0].getState_Polygon());
  }catch(e){ out.polyErr=String(e&&e.message||e).slice(0,150); }
  // ---- 4) designators: rotate to component angle, 180-flip mirrors anchor along u ----
  comps=await eda.pcb_PrimitiveComponent.getAll(); by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const ovr={}; for(const [ref,X,Y,r] of OVR) ovr[ref]=[X,Y,r];
  const changed=[]; const derr=[]; let matchedBefore=0, mismBefore=0, seen=0;
  for(const c of comps){
    const ref=c.getState_Designator(); const cid=c.getState_PrimitiveId(); const crot=norm(c.getState_Rotation()); const cx=c.getState_X(), cy=c.getState_Y();
    let ats=[]; try{ ats=await eda.pcb_PrimitiveAttribute.getAll(cid); }catch(e){ continue; }
    const da=ats.find(a=>a.getState_Key()==='Designator'); if(!da) continue;
    seen++;
    const old=norm(da.getState_Rotation()); const ox=da.getState_X(), oy=da.getState_Y();
    if(old===crot) matchedBefore++; else mismBefore++;
    if(ovr[ref]){ const [X,Y,R]=ovr[ref]; try{ await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{rotation:R,x:X,y:Y}); changed.push([ref,old,'->',R,'ovr']); }catch(e){ derr.push([ref,String(e&&e.message||e).slice(0,60)]); } continue; }
    if(old!==crot){
      const delta=((crot-old)%360+360)%360;
      let nx=ox, ny=oy;
      if(delta===180){ ny=2*cy-oy; nx=ox; }   // mirror along u (EDA Y)
      try{ await eda.pcb_PrimitiveAttribute.modify(da.getState_PrimitiveId(),{rotation:crot,x:nx,y:ny}); changed.push([ref,old,crot,delta]); }catch(e){ derr.push([ref,String(e&&e.message||e).slice(0,60)]); }
    }
  }
  out.des={seen:seen, matchedBefore:matchedBefore, mismatchBefore:mismBefore, changed:changed.length, list:changed, errs:derr};
  await sleep(600);
  out.save=await eda.pcb_Document.save(); await sleep(800);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
