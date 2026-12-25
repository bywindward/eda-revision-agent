const out={steps:[]}; const sleep=ms=>new Promise(r=>setTimeout(r,ms));
function stubDir(rot){ const r=((rot%360)+360)%360; if(r===0) return [12,0]; if(r===90) return [0,12]; if(r===180) return [-12,0]; if(r===270) return [0,-12]; return [10,0]; }
async function search(t){ for(let i=0;i<12;i++){ try{ const a=await eda.lib_Device.search(t); if(a&&a.length) return a; }catch(e){} await sleep(900); } return []; }
try{
  let pages=null; for(let i=0;i<25;i++){ try{pages=await eda.dmt_Schematic.getAllSchematicPagesInfo();}catch(e){} if(pages&&pages.length)break; await sleep(1000);}
  const p2=pages.find(p=>p.name==='P2'); const pid=p2.uuid;
  await eda.dmt_EditorControl.openDocument(pid); try{await eda.dmt_EditorControl.waitForDocumentReady(pid);}catch(e){} await sleep(1500);
  let cs=null; for(let i=0;i<12;i++){ try{await eda.dmt_EditorControl.activateDocument(pid);}catch(e){} await sleep(700); try{cs=await eda.sch_PrimitiveComponent.getAll(); if(cs&&cs.length)break;}catch(e){} await sleep(600); }
  const arr=await search('C172771'); const dev=(arr||[]).find(x=>x.supplierId==='C172771')||arr[0];
  out.dev=dev?{name:dev.name,fp:dev.footprintName}:null;
  const spec=[['BT1','BAT+',560,760],['BT2','GND',560,820]];
  for(const [des,net,x,y] of spec){
    const st={des};
    try{
      const nc=await eda.sch_PrimitiveComponent.create(dev, x, y);
      if(!nc) throw new Error('create empty');
      st.pid=nc.getState_PrimitiveId();
      const m=await eda.sch_PrimitiveComponent.modify(st.pid,{designator:des});
      const pins=await nc.getAllPins();
      st.pins=pins.map(p=>[p.pinNumber,p.x,p.y,p.rotation]);
      st.wires=[];
      for(const p of pins){
        const d=stubDir(p.rotation);
        try{ const w=await eda.sch_PrimitiveWire.create([p.x,p.y,p.x+d[0],p.y+d[1]], net); st.wires.push([p.pinNumber,net,[p.x+d[0],p.y+d[1]],w&&w.getState_PrimitiveId?w.getState_PrimitiveId():null]); }catch(e){ st.wires.push(['ERR',String(e&&e.message||e).slice(0,80)]); }
      }
    }catch(e){ st.err=String(e&&e.message||e).slice(0,160); }
    out.steps.push(st); await sleep(300);
  }
  await sleep(1200);
  try{ await eda.sch_Document.waitForAllDocsConsistent(); }catch(e){}
  await sleep(800);
  out.save=await eda.sch_Document.save();
  try{ out.nl=await eda.sch_Netlist.getNetlist('Protel2'); }catch(e){ out.nlErr=String(e&&e.message||e).slice(0,120); }
}catch(e){out.err=String(e&&e.stack?e.stack:e).slice(0,300);}
return JSON.stringify(out);
