const E={"dels": ["19e778aa0f3b7a4e", "1ac7b098ed67577a", "ad27b34c76bc4eee", "c1cc0ed6aede1512", "f852fd2dbb3661fd", "080a16d6b0c16de6", "3e86ed257ec2b172", "11d97de0310bf57b", "24b5370ab3b747ee", "daa1e33aeed5720d", "6b5c0e7bc31628a3", "0ce40a7ca6c8fb9c"], "lines": [{"net": "VSYS", "lay": 1, "u1": 70.51, "v1": 11.3, "u2": 70.85, "v2": 11.64, "w": 10}, {"net": "VSYS", "lay": 1, "u1": 70.85, "v1": 11.64, "u2": 70.85, "v2": 12.46, "w": 10}, {"net": "VSYS", "lay": 1, "u1": 70.85, "v1": 12.46, "u2": 70.51, "v2": 12.8, "w": 10}, {"net": "VSYS", "lay": 1, "u1": 70.51, "v1": 12.8, "u2": 70.51, "v2": 13.8, "w": 10}, {"net": "VSYS", "lay": 2, "u1": 4.55, "v1": 23, "u2": 4.61, "v2": 23.58, "w": 10}, {"net": "VSYS", "lay": 2, "u1": 5.07, "v1": 23.99, "u2": 8.73, "v2": 23.89, "w": 10}, {"net": "SIM_DATA", "lay": 1, "u1": 53.25, "v1": 14.1, "u2": 54.2, "v2": 14.03, "w": 10}, {"net": "SIM_DATA", "lay": 1, "u1": 54.65, "v1": 13.55, "u2": 54.65, "v2": 11.72, "w": 10}, {"net": "SIM_DATA", "lay": 1, "u1": 66.64, "v1": 35.24, "u2": 68.04, "v2": 35.17, "w": 10}, {"net": "SIM_DATA", "lay": 1, "u1": 66.4, "v1": 34.67, "u2": 66.4, "v2": 35.01, "w": 10}, {"net": "VSYS", "lay": 2, "u1": 4.61, "v1": 23.58, "u2": 5.07, "v2": 23.99, "w": 10}, {"net": "SIM_DATA", "lay": 1, "u1": 54.2, "v1": 14.03, "u2": 54.65, "v2": 13.55, "w": 10}, {"net": "SIM_DATA", "lay": 1, "u1": 66.64, "v1": 35.24, "u2": 66.4, "v2": 35.01, "w": 10}], "vias": []};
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
