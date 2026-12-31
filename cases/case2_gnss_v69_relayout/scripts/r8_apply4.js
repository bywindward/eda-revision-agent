const E={"dels": ["8be9ae3773434d6f", "67794b4a1602a710", "de07be042930e742", "a3ad555de6e81aa9", "e14b2bfd9f6b3d33", "44ba6201f7dd9a4d", "4e9b1908d6699dae", "ce0811164dac6e04", "2f47150da19e5da1", "c958bb68a9e15444", "34bd3b940cd6e807", "e31cce953f883f24", "7556c871e69ee39e"], "lines": [{"net": "GND", "lay": 1, "u1": 58.44, "v1": 9.71, "u2": 59.6, "v2": 9.7, "w": 10}, {"net": "3V3", "lay": 2, "u1": 66.11, "v1": 24.25, "u2": 66.05, "v2": 24.67, "w": 10}, {"net": "USB_DP", "lay": 1, "u1": 36.55, "v1": 29.7, "u2": 36.47, "v2": 29.78, "w": 7.5}, {"net": "USB_DP", "lay": 1, "u1": 36.47, "v1": 29.78, "u2": 36, "v2": 29.78, "w": 10}, {"net": "4G_PWRKEY", "lay": 1, "u1": 52.35, "v1": 9.69, "u2": 53.25, "v2": 9.7, "w": 10}, {"net": "SW_L1", "lay": 2, "u1": 12.03, "v1": 19.5, "u2": 9.77, "v2": 19.47, "w": 10}, {"net": "SW_L1", "lay": 2, "u1": 8.71, "v1": 19.47, "u2": 8.56, "v2": 19.5, "w": 10}], "vias": []};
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
