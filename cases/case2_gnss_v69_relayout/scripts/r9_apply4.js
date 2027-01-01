const E={"dels": ["04938d988cf39524", "7df3fb08796125f5", "2808e033a724478b", "a043a48817e17dd0", "6e3c2a8b06cb5af5", "6f76b8940e89397e", "56a9eabd1b084152", "b4f7cb2fb5044da4", "6b4e8a3b81eeb1a3", "53dfb459e9c46d16", "6c7832f7b93101b0", "4382173e019915fb", "374553f7e6c4dbf4", "8f7f65e459240b1f"], "lines": [{"net": "LCD_SCLK", "lay": 1, "u1": 48.39, "v1": 21.2, "u2": 48.45, "v2": 22.25, "w": 10}, {"net": "USB_DP", "lay": 1, "u1": 36.0, "v1": 29.78, "u2": 36.47, "v2": 29.78, "w": 10}, {"net": "USB_DP", "lay": 1, "u1": 36.47, "v1": 29.78, "u2": 36.55, "v2": 29.7, "w": 7.5}, {"net": "USB_DM", "lay": 1, "u1": 36.2, "v1": 27.82, "u2": 36.25, "v2": 28.8, "w": 10}, {"net": "SW_L1", "lay": 2, "u1": 9.77, "v1": 19.47, "u2": 12.03, "v2": 19.5, "w": 10}, {"net": "SW_L1", "lay": 2, "u1": 8.71, "v1": 19.47, "u2": 8.56, "v2": 19.5, "w": 10}, {"net": "4G_OE", "lay": 1, "u1": 23.41, "v1": 26.87, "u2": 24.08, "v2": 26.85, "w": 10}, {"net": "VSYS", "lay": 17, "u1": 4.65, "v1": 23.25, "u2": 6.9, "v2": 21.0, "w": 10}, {"net": "VSYS", "lay": 17, "u1": 6.9, "v1": 21.0, "u2": 7.45, "v2": 21.0, "w": 10}], "vias": []};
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
