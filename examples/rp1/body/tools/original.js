// Render only browser-supplied files that match this revision and its SI units.
const schematic=meshes.slice();
let originals=[],busy=false;
function useAppearance(useOriginal){
  for(const old of meshes) old.visible=false;
  meshes.splice(0,meshes.length,...(useOriginal?originals:schematic));
  for(const current of meshes) current.visible=true;
  $('restore').hidden=!useOriginal;
  $('appearance').textContent=useOriginal?'上游外观 · 33 份 STL':'自绘示意 · 29 连杆';
  $('status').textContent=useOriginal?'原版外观已校验 · 仅本页使用':'外形为项目示意，运动按原关节链计算。';
  paint();dirty=true;
}
async function readMesh(meta,bytes){
  const dv=new DataView(bytes);
  if(meta.size!==bytes.byteLength||84+50*dv.getUint32(80,true)!==meta.size)throw Error(meta.name);
  const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
  if(hash!==meta.sha256)throw Error(meta.name);
  const vertices=new Float32Array(dv.getUint32(80,true)*9);
  for(let at=96,k=0;at<bytes.byteLength;at+=50){
    for(let j=0;j<9;j++)vertices[k++]=dv.getFloat32(at+4*j,true)*1000;
  }
  const g=new CAD.BufferGeometry();
  g.setAttribute('position',new CAD.BufferAttribute(vertices,3));g.computeVertexNormals();
  const o=solid(g,meta.color);o.tag=meta.link;o.c0=meta.color;o.visible=false;
  return o;
}
async function loadAppearance(files){
  if(busy)return;
  if(originals.length)return useAppearance(true);
  busy=true;$('remote').disabled=$('local').disabled=true;
  const pending=[],cancel=new AbortController();
  let index=0;
  async function get(meta){
    if(files){
      const f=files.find(f=>f.name===meta.name);
      if(!f)throw Error(meta.name);
      return f.arrayBuffer();
    }
    const name=encodeURIComponent(meta.name);
    for(const url of ['https://raw.githubusercontent.com/Roboparty/rp1_description/'+MODEL.source+'/meshes/'+name,
      'https://api.github.com/repos/Roboparty/rp1_description/contents/meshes/'+name+'?ref='+MODEL.source]){
      try{
        const r=await fetch(url,{headers:{Accept:'application/vnd.github.raw+json'},credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.any([cancel.signal,AbortSignal.timeout(30000)])});
        if(r.ok){const bytes=await r.arrayBuffer();if(bytes.byteLength===meta.size)return bytes;}
      }catch(e){if(cancel.signal.aborted)throw e;}
    }
    throw Error(meta.name);
  }
  async function run(){
    while(index<VISUALS.length&&!cancel.signal.aborted){
      const meta=VISUALS[index++];
      const mesh=await readMesh(meta,await get(meta));
      if(cancel.signal.aborted){mesh.geometry.dispose();mesh.material.dispose();scene.remove(mesh);return}
      pending.push(mesh);
      $('status').textContent='校验原始外观  '+pending.length+' / '+VISUALS.length;
    }
  }
  try{
    $('status').textContent='正在读取 33 份外观网格…';
    await Promise.all([run(),run(),run()]);
    originals=pending;
    useAppearance(true);
  }catch(e){
    cancel.abort();
    for(const m of pending){scene.remove(m);m.geometry.dispose();m.material.dispose()}
    $('status').textContent='未载入 '+e.message+'，已保留示意模型。可选取原版 meshes 文件夹。';
  }finally{
    busy=false;$('remote').disabled=$('local').disabled=false;
  }
}
$('remote').onclick=()=>loadAppearance();
$('local').onclick=()=>$('folder').click();
$('folder').onchange=e=>{loadAppearance([...e.target.files]);e.target.value=''};
$('restore').onclick=()=>useAppearance(false);
