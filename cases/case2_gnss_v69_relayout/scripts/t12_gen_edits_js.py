# -*- coding: utf-8 -*-
"""T12: edits json {dels:[], lines:[{net,lay,u1,v1,u2,v2,w}], vias:[{net,u,v,d,h}]} -> t12_apply_edits.js
   用法: python t12_gen_edits_js.py <edits.json> [out.js]
"""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
src = sys.argv[1]
out_js = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, 't12_apply_edits.js')
E = json.load(open(src, encoding='utf-8'))
E.setdefault('dels', []); E.setdefault('lines', []); E.setdefault('vias', [])
js = r'''const E=__E__; const out={logs:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms)); const S=39.3701; const X=v=>500+(36.1-v)*S, Y=u=>-u*S;
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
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
'''
js = js.replace('__E__', json.dumps(E, ensure_ascii=False, separators=(',', ':')))
open(out_js, 'w', encoding='utf-8').write(js)
print('written', out_js, len(js), 'dels', len(E['dels']), 'lines', len(E['lines']), 'vias', len(E['vias']))
