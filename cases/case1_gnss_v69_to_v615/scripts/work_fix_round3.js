const U1=[["1",-344.49,347.87,0.0,59.06,35.43],["2",-344.49,297.87,0.0,59.06,35.43],["3",-344.49,247.87,0.0,59.06,35.43],["4",-344.49,197.87,0.0,59.06,35.43],["5",-344.49,147.87,0.0,59.06,35.43],["6",-344.49,97.87,0.0,59.06,35.43],["7",-344.49,47.87,0.0,59.06,35.43],["8",-344.49,-2.13,0.0,59.06,35.43],["9",-344.49,-52.13,0.0,59.06,35.43],["10",-344.49,-102.13,0.0,59.06,35.43],["11",-344.49,-152.13,0.0,59.06,35.43],["12",-344.49,-202.13,0.0,59.06,35.43],["13",-344.49,-252.13,0.0,59.06,35.43],["14",-344.49,-302.13,180.0,59.06,35.43],["15",-275.0,-351.34,90.0,59.06,35.43],["16",-225.0,-351.34,90.0,59.06,35.43],["17",-175.0,-351.34,90.0,59.06,35.43],["18",-125.0,-351.34,90.0,59.06,35.43],["19",-75.0,-351.34,90.0,59.06,35.43],["20",-25.0,-351.34,90.0,59.06,35.43],["21",25.0,-351.34,90.0,59.06,35.43],["22",75.0,-351.34,90.0,59.06,35.43],["23",125.0,-351.34,90.0,59.06,35.43],["24",175.0,-351.34,90.0,59.06,35.43],["25",225.0,-351.34,90.0,59.06,35.43],["26",275.0,-351.34,90.0,59.06,35.43],["27",344.49,-302.13,0.0,59.06,35.43],["28",344.49,-252.13,0.0,59.06,35.43],["29",344.49,-202.13,0.0,59.06,35.43],["30",344.49,-152.13,0.0,59.06,35.43],["31",344.49,-102.13,0.0,59.06,35.43],["32",344.49,-52.13,0.0,59.06,35.43],["33",344.49,-2.13,0.0,59.06,35.43],["34",344.49,47.87,0.0,59.06,35.43],["35",344.49,97.87,0.0,59.06,35.43],["36",344.49,147.87,0.0,59.06,35.43],["37",344.49,197.87,0.0,59.06,35.43],["38",344.49,247.87,0.0,59.06,35.43],["39",344.49,297.87,0.0,59.06,35.43],["40",344.49,347.87,0.0,59.06,35.43]]; const out={}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function patchFp(des, fn){
  const comps=await eda.pcb_PrimitiveComponent.getAll(); let fp=null;
  for(const c of comps){ if(c.getState_Designator()===des){ fp=c.getState_Footprint(); break; } }
  const tabId=await eda.lib_Footprint.openInEditor(fp.uuid, fp.libraryUuid);
  await eda.dmt_EditorControl.waitForDocumentReady(tabId); await sleep(500);
  const src=await eda.sys_FileManager.getDocumentSource();
  const res=fn(src);
  const upd=await eda.lib_Footprint.updateDocumentSource(fp.uuid, fp.libraryUuid, res.text);
  await sleep(700); try{ await eda.dmt_EditorControl.closeDocument(tabId); }catch(e){}
  await sleep(500);
  return {name:fp.name, upd, ...res.info};
}
try{
  let pcbs=null; for(let i=0;i<25;i++){ try{pcbs=await eda.dmt_Pcb.getAllPcbsInfo();}catch(e){} if(pcbs&&pcbs.length)break; await sleep(1000);}
  const tab0=await eda.dmt_EditorControl.openDocument(pcbs[0].uuid); try{await eda.dmt_EditorControl.waitForDocumentReady(tab0||pcbs[0].uuid);}catch(e){} await sleep(1500);
  const map={}; for(const a of U1) map[a[0]]=a;
  out.u1=await patchFp('U1', (src)=>{
    let touched=0;
    const nl=src.split('\n').map(l=>{
      const t=l.trim(); if(!t) return l;
      const j=t.indexOf('}||'); if(j<0) return l;
      let h,b; try{ h=JSON.parse(t.slice(0,j+1)); b=JSON.parse(t.slice(j+3).replace(/\|$/,'')); }catch(e){ return l; }
      if(h.type!=='PAD'||!b||b.num===undefined) return l;
      const tg=map[String(b.num)]; if(!tg) return l;
      b.centerX=tg[1]; b.centerY=tg[2];
      if(b.defaultPad){ b.defaultPad.width=tg[4]; b.defaultPad.height=tg[5]; b.padAngle=tg[3]; }
      touched++;
      return JSON.stringify(h)+'||'+JSON.stringify(b)+'|';
    });
    return {text:nl.join('\n'), info:{touched}};
  });
  const DEL=new Set(['e2','e3','e44','e45']);
  out.j5=await patchFp('J5', (src)=>{
    let removed=0; const keep=[];
    for(const l of src.split('\n')){
      const t=l.trim(); let del=false;
      if(t){ const j=t.indexOf('}||'); if(j>0){ try{ const h=JSON.parse(t.slice(0,j+1)); if(h && DEL.has(h.id)) del=true; }catch(e){} } }
      if(del) removed++; else keep.push(l);
    }
    return {text:keep.join('\n'), info:{removed}};
  });
  out.save=await eda.pcb_Document.save();
}catch(e){out.err=String(e&&e.stack?e.stack:e).slice(0,300);}
return JSON.stringify(out);
