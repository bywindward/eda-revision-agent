const DEL=["004af10f7812de24", "170f74be409fdbae", "1948d4aae93751b2", "1d5e05c5964eae51", "25d2afb31f147b72", "26a1716e417f064e", "29cfaf7093082435", "310ab304b16e5db2", "31f4f7ce0437f2cc", "32a08aba688cb9f7", "37f021bd354a196f", "3de5cb75f17c678c", "4ac07ae3b313df89", "5b4faab09f107077", "5beb255e191fa606", "63e4b2007f953c1a", "66f04688dc628193", "6fa5e9956bfee83b", "6fd86bdde08de3e2", "7551a4d7ed3b2388", "781aead34c410b70", "82825293d51d61c7", "8384bfdd65f89508", "84cd8864360ea284", "858faa7258725579", "913f45773cc10864", "93f2edc0a810d8cc", "959db53bc2c294b0", "9d14ee46b1083488", "adc19934961b5dfb", "b7ed5edc339a5d7b", "be298ab795facaa3", "bf8d31acf644bcad", "ca9e8883c50ccf25", "ce9ddc938f5d51f2", "e2ae6d639cd237eb", "e6734ada2927d85f", "ec038050b2574fab", "ed382f5c7a1bec1e", "ee4891fdc00354b0", "f1194f79b65de84b", "fac18fc05040818a"];
const MV=[["U7",1576.772,-2007.875,90]];
const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<80;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab||pcbs[0].uuid);}catch(e){} await sleep(1500); try{await eda.dmt_EditorControl.activateDocument(tab||pcbs[0].uuid);}catch(e){} await sleep(1200);
  let nd=0,ndv=0;
  for(const id of DEL){ try{ await eda.pcb_PrimitiveLine.delete(id); nd++; }catch(e){} try{ await eda.pcb_PrimitiveVia.delete(id); ndv++; }catch(e){} }
  out.deleted={lines:nd,vias:ndv};
  let comps=await eda.pcb_PrimitiveComponent.getAll(); let by={}; for(const c of comps) by[c.getState_Designator()]=c;
  out.moved=[];
  for(const [ref,x,y,rot] of MV){ const c=by[ref]; if(!c){out.moved.push(ref+' missing');continue;} try{ await eda.pcb_PrimitiveComponent.modify(c.getState_PrimitiveId(),{x:x,y:y,rotation:rot}); out.moved.push(ref+' ok'); }catch(e){ out.moved.push(ref+':ERR '+String(e&&e.message||e)); } }
  await sleep(600); out.save=await eda.pcb_Document.save(); await sleep(1200);
}catch(e){ out.err=String(e&&e.stack?e.stack:e).slice(0,300); }
return JSON.stringify(out);
