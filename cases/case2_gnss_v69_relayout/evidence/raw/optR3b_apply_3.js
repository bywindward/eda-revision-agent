const E={"dels":["835f3804769c3e39","b54b8041d9704614","e2e6dab9a997609c","1c18f301168eb6f2","2ada07bc3eb45409","18a6bca91d1e3c66","77cacb11f458004a","59574dd15005c55d","6eacacf4112b6ab0","b1d4953348f12040","480738c94de11298","01838168fac36a27","8404481cd05bc694","fc2c98c9d9b73f23","32e55738ce5c8fdf","575d850f67f05a55","deecb11f2707120b","de421487326f2946","c616a8db2590b21e","815e300d4804e647","c9371638ea824fa5","9440259b6dea6d08","bf9eaecc294e97c8","3b32756a8f5f3067","01c280cfaff408a0","c1a7f022e401e09a"],"delv":["b4477cf929190f30","336c6f83d573ba93","a6f9012524c587c8","3e1069b1955db2b6"],"lines":[{"net":"LED2_A","lay":2,"u1":26.15,"v1":5.0,"u2":26.15,"v2":4.15,"w":10},{"net":"LED2_A","lay":2,"u1":26.15,"v1":4.15,"u2":37.8,"v2":4.15,"w":10},{"net":"LED2_A","lay":2,"u1":37.8,"v1":4.15,"u2":37.8,"v2":3.7,"w":10},{"net":"LED2_A","lay":2,"u1":37.8,"v1":3.7,"u2":38.4,"v2":3.7,"w":10},{"net":"LED2_A","lay":2,"u1":38.4,"v1":3.7,"u2":38.65,"v2":3.95,"w":10},{"net":"LED2_A","lay":2,"u1":38.65,"v1":3.95,"u2":38.65,"v2":4.0,"w":10},{"net":"3V3","lay":2,"u1":26.58,"v1":2.62,"u2":26.58,"v2":3.55,"w":10},{"net":"3V3","lay":2,"u1":29.38,"v1":2.62,"u2":29.38,"v2":3.55,"w":10},{"net":"3V3","lay":2,"u1":32.18,"v1":2.62,"u2":32.18,"v2":3.55,"w":10},{"net":"3V3","lay":2,"u1":34.98,"v1":2.62,"u2":34.98,"v2":3.55,"w":10}],"vias":[{"net":"3V3","u":26.58,"v":3.55,"d":23.622,"h":11.811},{"net":"3V3","u":29.38,"v":3.55,"d":23.622,"h":11.811},{"net":"3V3","u":32.18,"v":3.55,"d":23.622,"h":11.811},{"net":"3V3","u":34.98,"v":3.55,"d":23.622,"h":11.811}],"moves":[["C9",1818.111,-1076.772,270],["C10",1818.111,-1187.009,270],["C11",1818.111,-1297.245,270],["C25",1818.111,-1407.481,270]]}; const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701; const X=v=>500+(36.1-v)*S, Y=u=>-u*S;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let nl=0,nv=0; const miss=[];
  for(const id of E.dels){ try{ if(await eda.pcb_PrimitiveLine.delete(id)) nl++; else miss.push(id); }catch(e){ miss.push(id); } }
  for(const id of E.delv){ try{ if(await eda.pcb_PrimitiveVia.delete(id)) nv++; else miss.push(id); }catch(e){ miss.push(id); } }
  out.deleted={lines:nl,vias:nv,miss:miss};
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  const merr=[]; let nm=0;
  for(const [ref,x,y,rot] of E.moves){ const c=by[ref]; if(!c){ merr.push(ref+' missing'); continue; } try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); nm++; }catch(e){ merr.push(ref+':'+String(e&&e.message||e).slice(0,60)); } }
  out.moved=nm; out.merr=merr; await sleep(800);
  let na=0; const lerr=[]; const verr=[];
  for(const l of E.lines){ try{ await eda.pcb_PrimitiveLine.create(l.net, l.lay, X(l.v1), Y(l.u1), X(l.v2), Y(l.u2), l.w, false); na++; }catch(e){ lerr.push([l.net,String(e&&e.message||e).slice(0,60)]); } }
  for(const v of E.vias){ try{ await eda.pcb_PrimitiveVia.create(v.net, X(v.v), Y(v.u), v.h||11.811, v.d||23.622); na++; }catch(e){ verr.push([v.net,String(e&&e.message||e).slice(0,60)]); } }
  out.added=na; out.lerr=lerr; out.verr=verr; await sleep(800);
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){ out.rbErr=String(e&&e.message||e).slice(0,100); }
  await sleep(2000);
  out.save=await eda.pcb_Document.save(); await sleep(1500);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,400); }
return JSON.stringify(out);
