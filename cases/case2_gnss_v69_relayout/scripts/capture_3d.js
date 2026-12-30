// Read-only 3D preview capture via LCEDA Pro headless API (v4.1.118+).
// Usage: python tools/run_work.py <project_dir_copy> cases/case2_gnss_v69_relayout/scripts/capture_3d.js out.json
// out.json contains value JSON with front/back PNG base64 (decode to files; crop black margins if desired).
// NOTE: run on a COPY of the project; this script never calls save().
const out = {}; const sleep = ms => new Promise(r => setTimeout(r, ms));
const b64 = async b => { const buf = new Uint8Array(await b.arrayBuffer()); let s = ''; const CH = 0x8000; for (let i = 0; i < buf.length; i += CH) s += String.fromCharCode.apply(null, buf.subarray(i, i + CH)); return btoa(s); };
// Case 2 board centre in EDA mil coordinates (X 500..1921, Y 0..-2834): adjust for other boards.
const C = { x: 1210.5, y: -1417.3, z: 0 };
const poses = {
  front: { position: { x: C.x - 4500, y: C.y - 1500, z: 3400 }, target: C, up: { x: 0, y: 0, z: 1 }, scale: 0.32, isOrth: false },
  back:  { position: { x: C.x - 4600, y: C.y + 1600, z: -3400 }, target: C, up: { x: 0, y: 0, z: -1 }, scale: 0.27, isOrth: false }
};
try {
  let pcbs = null; for (let i = 0; i < 60; i++) { try { pcbs = await eda.dmt_Pcb.getAllPcbsInfo(); } catch (e) {} if (pcbs && pcbs.length) break; await sleep(1000); }
  if (!pcbs || !pcbs.length) throw new Error('no pcb info');
  const pcb = pcbs[0];
  const tab = await eda.dmt_EditorControl.openDocument(pcb.uuid);
  try { await eda.dmt_EditorControl.waitForDocumentReady(tab || pcb.uuid); } catch (e) {}
  await sleep(1500); try { await eda.dmt_EditorControl.activateDocument(tab || pcb.uuid); } catch (e) {} await sleep(1500);
  const pv = await eda.dmt_EditorControl.openPcb3DPreview(tab);
  try { await eda.dmt_EditorControl.waitForDocumentReady(pv); } catch (e) {}
  await sleep(4500);
  for (const name of Object.keys(poses)) {
    try { await eda.pcb_3DPreview.setCamera(poses[name]); } catch (e) { out[name + '_setErr'] = String(e).slice(0, 300); continue; }
    await sleep(5000);
    try { const img = await eda.dmt_EditorControl.getCurrentRenderedAreaImage(pv); if (img) out[name] = { size: img.size, type: img.type, b64: await b64(img) }; } catch (e) { out[name + '_err'] = String(e).slice(0, 300); }
  }
} catch (e) { out.err = String(e && e.stack ? e.stack : e).slice(0, 600); }
return JSON.stringify(out);
