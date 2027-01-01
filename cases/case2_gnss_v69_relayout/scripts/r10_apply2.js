const E={"dels": [], "lines": [{"net": "3V3", "lay": 2, "u1": 63.29, "v1": 15.7, "u2": 63.45, "v2": 16.59, "w": 10}, {"net": "4G_RST_ESP", "lay": 2, "u1": 63.29, "v1": 13.8, "u2": 61.15, "v2": 16.0, "w": 10}, {"net": "4G_RST_ESP", "lay": 2, "u1": 61.15, "v1": 16.0, "u2": 61.15, "v2": 16.5, "w": 10}, {"net": "4G_RST_ESP", "lay": 2, "u1": 61.15, "v1": 16.5, "u2": 60.9, "v2": 16.75, "w": 10}, {"net": "4G_RST_ESP", "lay": 2, "u1": 60.9, "v1": 16.75, "u2": 60.9, "v2": 17.0, "w": 10}, {"net": "4G_RST_ESP", "lay": 2, "u1": 60.9, "v1": 17.0, "u2": 60.65, "v2": 17.25, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 60.65, "v1": 17.25, "u2": 58.15, "v2": 17.25, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 58.15, "v1": 17.25, "u2": 57.4, "v2": 18.0, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 57.4, "v1": 18.0, "u2": 55.4, "v2": 18.0, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 55.4, "v1": 18.0, "u2": 55.15, "v2": 17.75, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 55.15, "v1": 17.75, "u2": 55.15, "v2": 16.25, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 55.15, "v1": 16.25, "u2": 51.15, "v2": 12.25, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 51.15, "v1": 12.25, "u2": 50.15, "v2": 12.25, "w": 10}, {"net": "4G_RST_ESP", "lay": 18, "u1": 50.15, "v1": 12.25, "u2": 49.65, "v2": 11.75, "w": 10}, {"net": "4G_RST_ESP", "lay": 1, "u1": 49.65, "v1": 11.75, "u2": 49.15, "v2": 11.25, "w": 10}, {"net": "4G_RST_ESP", "lay": 1, "u1": 49.15, "v1": 11.25, "u2": 47.75, "v2": 11.15, "w": 10}, {"net": "4G_RESET", "lay": 2, "u1": 65.17, "v1": 14.75, "u2": 67.65, "v2": 14.75, "w": 10}, {"net": "4G_RESET", "lay": 2, "u1": 67.65, "v1": 14.75, "u2": 67.9, "v2": 14.5, "w": 10}, {"net": "4G_RESET", "lay": 2, "u1": 67.9, "v1": 14.5, "u2": 69.65, "v2": 14.5, "w": 10}, {"net": "4G_RESET", "lay": 2, "u1": 69.65, "v1": 14.5, "u2": 69.89, "v2": 14.37, "w": 10}], "vias": [{"net": "3V3", "u": 63.45, "v": 16.59, "d": 23.622, "h": 11.811}, {"net": "4G_RST_ESP", "u": 60.65, "v": 17.25, "d": 23.622, "h": 11.811}, {"net": "4G_RST_ESP", "u": 49.65, "v": 11.75, "d": 23.622, "h": 11.811}]};
const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701; const X=v=>500+(36.1-v)*S, Y=u=>-u*S;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let nd=0, ndv=0;
  for(const id of E.dels){ try{ await eda.pcb_PrimitiveLine.delete(id); nd++; }catch(e){} try{ await eda.pcb_PrimitiveVia.delete(id); ndv++; }catch(e){} }
  out.deleted={lines:nd,vias:ndv};
  let nl=0; const lerr=[];
  for(const l of E.lines){ try{ await eda.pcb_PrimitiveLine.create(l.net, l.lay, X(l.v1), Y(l.u1), X(l.v2), Y(l.u2), l.w, false); nl++; }catch(e){ if(lerr.length<6) lerr.push([l.net,String(e&&e.message||e).slice(0,50)]); } }
  out.addLines=nl; out.lerr=lerr;
  let nv=0; const verr=[];
  for(const v of E.vias){ try{ await eda.pcb_PrimitiveVia.create(v.net, X(v.v), Y(v.u), v.h, v.d); nv++; }catch(e){ if(verr.length<6) verr.push([v.net,String(e&&e.message||e).slice(0,50)]); } }
  out.addVias=nv; out.verr=verr;
  try{ const po=await eda.pcb_PrimitivePour.rebuildAllCopperRegions(); out.poured=po?po.length:null; }catch(e){}
  await sleep(1200); out.save=await eda.pcb_Document.save(); await sleep(1200);
  out.done=1;
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
