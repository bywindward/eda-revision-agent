const E={"dels":["600fa38961b22e0b","a511c65c992547f9","3c18a763c0ae2122","6682203a26b23cf5","2ec046db125c3bf5","5c3272e5c2930084","0f4117896f052f9d","4097696074313ddf","c90b8633981d4668","3e3009fb43ff4624","044f3d3ba118618e"],"delv":[],"lines":[{"net":"VUSB","lay":2,"u1":50.47,"v1":10.82,"u2":49.3,"v2":10.82,"w":32},{"net":"GND","lay":2,"u1":49.3,"v1":12.37,"u2":48.1,"v2":12.37,"w":10},{"net":"GND","lay":2,"u1":49.3,"v1":12.37,"u2":49.99,"v2":13.46,"w":10},{"net":"LCD_BL_EN","lay":2,"u1":38.64,"v1":19.5,"u2":38.64,"v2":19.1,"w":10},{"net":"LCD_BL_EN","lay":2,"u1":38.64,"v1":19.1,"u2":38.64,"v2":18.34,"w":10},{"net":"LCD_BL_EN","lay":2,"u1":38.64,"v1":19.1,"u2":47.05,"v2":19.1,"w":10},{"net":"LCD_BL_EN","lay":2,"u1":47.05,"v1":19.1,"u2":46.71,"v2":18.35,"w":10},{"net":"LCD_BK","lay":2,"u1":42.51,"v1":16.88,"u2":42.51,"v2":18.35,"w":10},{"net":"LCD_CS","lay":2,"u1":43.59,"v1":15.49,"u2":43.59,"v2":18.35,"w":10},{"net":"GND","lay":2,"u1":38.3,"v1":16.71,"u2":38.64,"v2":17.6,"w":10},{"net":"GND","lay":2,"u1":45.69,"v1":17.16,"u2":45.69,"v2":18.35,"w":10}],"vias":[]}; const MV=[["C30", 1464.567, -1940.946, 180], ["Q3", 1190.945, -1559.056, 90], ["R27", 1198.819, -1653.544, 90], ["R28", 1198.819, -1736.221, 90], ["R32", 1198.819, -1818.899, 90]]; const out={logs:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701; const X=v=>500+(36.1-v)*S, Y=u=>-u*S;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  { let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c; let nm=0; const merr=[]; for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){merr.push(ref);continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); nm++; }catch(e){ merr.push(ref); } } out.moves={n:nm,err:merr}; await sleep(600); }
  // delete by id: try line then via (ids are globally unique)
  let ndl=0, ndv=0; const derr=[];
  for(const id of (E.dels||[])){ try{ if(await eda.pcb_PrimitiveLine.delete(id)){ ndl++; } else if(derr.length<12) derr.push(id); }catch(e){ if(derr.length<12) derr.push(id); } }
  for(const id of (E.delv||[])){ try{ if(await eda.pcb_PrimitiveVia.delete(id)){ ndv++; } else if(derr.length<12) derr.push(id); }catch(e){ if(derr.length<12) derr.push(id); } }
  out.deleted={lines:ndl,vias:ndv,miss:derr};
  let nl=0; const lerr=[];
  for(const l of E.lines){ try{ await eda.pcb_PrimitiveLine.create(l.net, l.lay, X(l.v1), Y(l.u1), X(l.v2), Y(l.u2), l.w, false); nl++; }catch(e){ if(lerr.length<8) lerr.push([l.net,String(e&&e.message||e).slice(0,70)]); } }
  out.addLines=nl; out.lerr=lerr;
  let nv=0; const verr=[];
  for(const v of E.vias){ try{ await eda.pcb_PrimitiveVia.create(v.net, X(v.v), Y(v.u), v.h||11.811, v.d||23.622); nv++; }catch(e){ if(verr.length<8) verr.push([v.net,String(e&&e.message||e).slice(0,70)]); } }
  out.addVias=nv; out.verr=verr;
  await sleep(1000);
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,120); }
  await sleep(2000);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
  try{ const d=await eda.pcb_Drc.checkDetailed(); out.drcTotal=d.totalCount; const by={}; const vs=[];
    for(const v of (d.violations||[])){ const k=v.errorType+' / '+v.ruleName; by[k]=(by[k]||0)+1; if(v.errorType.indexOf('Safe')>=0||v.errorType.indexOf('Other')>=0) vs.push([v.errorType,v.obj1Type,v.obj2Type,Math.round(v.minDistance*0.254*1000)/1000,Math.round(v.position.x*10)/10,Math.round(v.position.y*10)/10]); }
    out.drcBy=by; out.ss=vs.slice(0,40);
  }catch(e){ out.drcErr=String(e&&e.message||e).slice(0,120); }
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
