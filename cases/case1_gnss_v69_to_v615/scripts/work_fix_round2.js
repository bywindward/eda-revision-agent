const J5PADS=[["1", 88.58, 208.7, 0.0, 23.62, 39.37, 0], ["2", 45.28, 208.7, 0.0, 23.62, 39.37, 0], ["3", 1.97, 208.7, 0.0, 23.62, 39.37, 0], ["4", -41.34, 208.7, 0.0, 23.62, 39.37, 0], ["5", -84.65, 208.7, 0.0, 23.62, 39.37, 0], ["6", -127.95, 208.7, 0.0, 23.62, 39.37, 0], ["7", -171.26, 208.7, 0.0, 23.62, 39.37, 0], ["8", -214.57, 208.7, 0.0, 23.62, 39.37, 0], ["CD", -257.87, 208.7, 0.0, 23.62, 39.37, 0], ["10", -267.72, 293.35, 0.0, 62.99, 94.49, 0], ["11", 141.73, 293.35, 0.0, 62.99, 94.49, 0], ["12", -267.72, 293.35, 0, 7.87, 7.87, 0], ["13", 141.73, 293.35, 0, 7.87, 7.87, 0]]; const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
try{
  let pcbs=null; for(let i=0;i<25;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab0=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab0||pcbs[0].uuid);}catch(e){} await sleep(1500);
  // --- A. fix 2 vias' nets
  const vias=await eda.pcb_PrimitiveVia.getAll();
  const fixList=[['VSYS',1169.13,-2525.65],['BAT+',1124.02,-2569.53]];
  out.viaFix=[];
  for(const [net,tx,ty] of fixList){
    let hit=null; for(const v of vias){ if(Math.abs(v.getState_X()-tx)<2 && Math.abs(v.getState_Y()-ty)<2){ hit=v; break; } }
    if(!hit){ out.viaFix.push([net,'notfound']); continue; }
    const x=hit.getState_X(), y=hit.getState_Y(), oldnet=hit.getState_Net(), id=hit.getState_PrimitiveId();
    try{ await eda.pcb_PrimitiveVia.delete(id); const nv=await eda.pcb_PrimitiveVia.create(net, x, y, 11.81, 23.62); out.viaFix.push([net,'ok',oldnet, x, y, nv&&nv.getState_PrimitiveId?nv.getState_PrimitiveId():null]); }
    catch(e){ out.viaFix.push([net,'ERR '+String(e&&e.message||e).slice(0,120)]); }
  }
  // --- B. J5 footprint rewrite
  const comps=await eda.pcb_PrimitiveComponent.getAll(); let fp=null;
  for(const cc of comps){ if(cc.getState_Designator()==='J5'){ fp=cc.getState_Footprint(); break; } }
  out.j5fp={name:fp.name,uuid:fp.uuid,lib:fp.libraryUuid};
  const tabId=await eda.lib_Footprint.openInEditor(fp.uuid, fp.libraryUuid);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId); await sleep(600);
  const src=await eda.sys_FileManager.getDocumentSource();
  const map={}; for(const a of J5PADS) map[a[0]]=a;
  let touched=0;
  const nl=src.split('\n').map(l=>{
    const t=l.trim(); if(!t) return l;
    const j=t.indexOf('}||'); if(j<0) return l;
    let h,b; try{ h=JSON.parse(t.slice(0,j+1)); b=JSON.parse(t.slice(j+3).replace(/\|$/,'')); }catch(e){ return l; }
    if(h.type!=='PAD'||!b||b.num===undefined) return l;
    const tg=map[String(b.num)]; if(!tg) return l;
    b.centerX=tg[1]; b.centerY=tg[2];
    if(b.defaultPad && typeof b.defaultPad.width==='number'){ b.defaultPad.width=tg[4]; b.defaultPad.height=tg[5]; b.padAngle=tg[3]; if(b.defaultPad.padType==='RECT') b.defaultPad.radius=tg[6]; }
    touched++;
    return JSON.stringify(h)+'||'+JSON.stringify(b)+'|';
  });
  out.j5touched=touched;
  out.j5upd=await eda.lib_Footprint.updateDocumentSource(fp.uuid, fp.libraryUuid, nl.join('\n'));
  await sleep(800); try{ await eda.dmt_EditorControl.closeDocument(tabId); }catch(e){}
  await sleep(1000);
  out.save=await eda.pcb_Document.save();
}catch(e){out.err=String(e&&e.stack?e.stack:e).slice(0,300);}
return JSON.stringify(out);
