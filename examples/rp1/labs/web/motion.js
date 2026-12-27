const T=CAD,K=D.key,$=s=>document.querySelector(s),v=$('#v'),vec=(...a)=>new T.Vector3(...a);
document.title=$('h1').textContent=D.title;$('#note').textContent=D.note;$('#tag').textContent=K+'    /    I1';$('#count').textContent='装配实例  ·  '+D.parts.length;
const atlas=K==='G9'?'G9.step.zip':'CELL.step';
$('#links').innerHTML='<a download href="'+atlas+'">总装 STEP'+(K==='G9'?' (ZIP)':'')+'</a><a download href="BOM.csv">BOM</a><a href="atlas.pdf">图册</a><a href="../index.html#'+K+'">说明</a>';
const drawings={"G9": ["G9.P20", "G9.C01", "G9.P21", "G9.C02", "G9.C03", "G9.G02", "G9.C04", "G9.G01", "G9.W04", "G9.S01", "G9.S03", "G9.S02", "G9.W02", "G9.W03", "G9.W01", "G9.P01", "G9.P00", "G9.P12", "G9.P10", "G9.P11"], "CELL": ["G24.KL", "Q3.T12", "Q3.T10", "Q3.T11", "G24.ER", "Q3.T01", "G18.ER", "G18.KL", "G18.EL", "G24.J01", "G18.KR", "Q3.A01", "G24.KR", "G18.J01", "Q3.A02", "G24.EL", "Q3.A12", "Q3.A10", "Q3.A11"]};
function drawing(id) {
 if(id.startsWith('ST')) return '　<a href="../station/'+id+'.pdf">图纸 PDF</a>　<a download href="../station/'+id+'.dxf">DXF</a>';
 const code=id.split('_').pop();
 const sheet=drawings[K].find(x=>x.endsWith('.'+code)&&(K==='G9'||x.startsWith('Q3.')||x.startsWith(id.startsWith('L_')?'G24.':'G18.')));
 return sheet?'　<a download href="'+sheet+'.dxf">'+sheet+' DXF</a>':'';
}
const r=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true}),scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.1,5000),meshes=[],btns=[];
v.append(r.domElement);cam.up.set(0,0,1);r.setPixelRatio(Math.min(devicePixelRatio,2));
const orbit=new T.OrbitControls(cam,r.domElement);orbit.addEventListener('change',draw);
scene.add(new T.HemisphereLight(0xfffffe,0xbac9d5,1.8));for(let [x,y,z,k] of [[2,-4,7,2.2],[-5,3,2,.9]]){let l=new T.DirectionalLight(0xfffcf3,k);l.position.set(x,y,z);scene.add(l)}
let mode='motion',pos=0,dir=0,prev=0,raf=0,ray=false,range=90,selected=-1;
for(const [i,p] of D.parts.entries()){
 const t=T.unzlibSync(Uint8Array.from(atob(p.mesh),c=>c.charCodeAt(0))),g=new T.BufferGeometry();
 g.setAttribute('position',new T.BufferAttribute(new Float32Array(t.buffer,0,p.n),3));g.setIndex(new T.BufferAttribute(new Uint32Array(t.buffer,p.n*4),1));g.computeVertexNormals();g.computeBoundingBox();
 const m=new T.Mesh(g,new T.MeshStandardMaterial({color:p.color,metalness:.22,roughness:.51,side:T.DoubleSide}));
 const edges=new T.LineSegments(new T.EdgesGeometry(g,25),new T.LineBasicMaterial({color:0x0a2838,transparent:true,opacity:.27}));m.add(edges);scene.add(m);meshes.push(m);
 let b=document.createElement('button');b.innerHTML='<i style="background:'+p.color+'"></i>'+p.id+'　'+p.name;b.onclick=()=>pick(i);$('nav').append(b);btns.push(b);
}
function pick(i){selected=i;let p=D.parts[i];btns.forEach((b,j)=>b.classList.toggle('sel',i===j));$('#detail').innerHTML='<b>'+p.id+'　'+p.name+'</b><p>'+p.material+' · '+p.grade+'</p><p>'+p.info+'</p><a download href="parts/'+p.id+'.step">单件 STEP ↗</a>'+ (p.printable?'　<a download href="print-fit/'+p.id+'.stl">试形 STL ↗</a>':'')+drawing(p.id);materials();draw()}
function draw(){r.render(scene,cam)}
function materials(){meshes.forEach((m,i)=>{let id=D.parts[i].id;let faint=(ray&&i!==selected)||(K==='G9'&&mode==='motion'&&(id==='G02'||/^B.1$/.test(id)));m.material.transparent=faint;m.material.opacity=faint?.13:1;m.material.depthWrite=!faint;m.children[0].material.opacity=faint?.08:.29;m.material.emissive.setHex(i===selected?0x432800:0);m.material.needsUpdate=true})}
const freeze=a=>Math.min(1,Math.max(0,a)),smooth=t=>{t=freeze(t);return t*t*(3-2*t)},seg=(t,a,b)=>smooth((t-a)/(b-a));
function spin(m,x,y,a){m.rotation.z=a;m.position.x=x-x*Math.cos(a)+y*Math.sin(a);m.position.y=y-y*Math.cos(a)-x*Math.sin(a)}
function set(t,fitOnly=false){
 let msg='';const e=mode==='explode',arm=(K.startsWith('H63')||K==='R42'),open=.5-.5*Math.cos(t*2*Math.PI),rise=1-seg(t,.1,.64),rel=seg(t,.68,.93);
 D.parts.forEach((p,i)=>{const m=meshes[i],id=p.id;m.position.set(0,0,0);m.rotation.set(0,0,0);
 if(e||arm){let s=smooth((t-.12*(p.stage-1))/.62);m.position.set(...p.move).multiplyScalar(s);msg='结构分组展开　/　位置示意，按原路复位';return}
 if(K==='G9'){
 if(p.spin){let [x,y,f]=p.spin;spin(m,x,y,t*18*Math.PI*f)}
 msg='输入 '+(9*t).toFixed(2)+' 转　·　中间轴 '+(-3*t).toFixed(2)+' 转　·　输出 '+t.toFixed(2)+' 转';
 }else if(K==='Q3'){
 let dock=seg(t,0,.35),turn=seg(t,.38,.69),up=seg(t,.72,1);
 if(id[0]==='A'){m.rotation.z=-turn*Math.PI/4;m.position.z=up*26}
 if(id!=='D01')m.position.y=-105*(1-dock);
 msg=t<.37?'沿导轨把工具送入停靠叉':t<.71?'转动腕侧槽盘　'+(45*turn).toFixed(1)+'°　/　使锁销对准入口':'轴向退出　'+(26*up).toFixed(1)+' mm　/　工具留在架上';
 }else if(K==='CELL'){
 if(id==='ST03'||id.startsWith('R_'))m.position.z=34*rise;
 if(id==='R_KL'||id==='R_KR')m.position.y=(id==='R_KL'?-8:8)*rel;
 if(id==='R_SR'){m.rotation.y=rel*8*Math.PI;m.position.x=-98*Math.sin(m.rotation.y);m.position.z+=98*(1-Math.cos(m.rotation.y))}
 msg=t<.1?'左手扶套　/　右手持轴预对中':t<.64?'沿 −Z 插入　·　轴肩离端面 '+(34*rise).toFixed(1)+' mm':t<.68?'轴肩到位　·　轴端保留 3 mm':'右夹爪松开　·　每侧退 '+(8*rel).toFixed(1)+' mm';
 }else{
 if(p.spin)m.position.y=p.spin[3]*8*open;
 if(id==='SR'){m.rotation.y=open*8*Math.PI;m.position.x=-55*Math.sin(m.rotation.y);m.position.z+=55*(1-Math.cos(m.rotation.y))}
 msg='双向丝杠转 '+(4*open).toFixed(2)+' 圈　/　单侧行程 '+(8*open).toFixed(1)+' mm';
 }
 });
 if(!fitOnly){pos=t;$('#slider').value=t*1000;$('#value').textContent=Math.round(100*t)+'%';$('#msg').textContent=msg;draw()}
}
function resize(){let w=v.clientWidth,h=v.clientHeight;if(w*h===0)return;let b=range*Math.max(1,h/w);cam.top=b;cam.bottom=-b;cam.right=b*w/h;cam.left=-cam.right;cam.updateProjectionMatrix();r.setSize(w,h);draw()}
function fit(){let a=new T.Box3();for(const t of [0,.5,1]){set(t,true);for(const m of meshes){m.updateMatrixWorld();a.union(m.geometry.boundingBox.clone().applyMatrix4(m.matrixWorld))}}let c=a.getCenter(vec()),d=a.getSize(vec());
 const f=vec(...(K==='CELL'?[1.4,-2,.92]:K==='G9'?[.37,-.74,1.8]:K==='Q3'?[1,-1,1.1]:[1.5,-1,1])).normalize();
 cam.position.copy(c).addScaledVector(f,700);cam.zoom=1;orbit.target.copy(c);orbit.update();range=.57*Math.max(d.z+.5*Math.max(d.x,d.y),.83*d.x,.83*d.y);if(K==='Q3')range*=1.12;if(K==='G9')range*=1.1;resize();set(pos)}
function stop(){cancelAnimationFrame(raf);dir=0;$('#go').textContent='播放'}
function run(k){if(dir===k)return stop();stop();dir=k;if(pos===1&&dir>0||pos===0&&dir<0)set(1-pos);prev=performance.now();$('#go').textContent='暂停';raf=requestAnimationFrame(tick)}
function tick(ts){if(!dir)return;let n=freeze(pos+dir*Math.min(90,ts-prev)/(K==='G9'?12000:6600));prev=ts;set(n);if(n===0||n===1)stop();else raf=requestAnimationFrame(tick)}
function switchMode(m){stop();mode=m;$('#act').classList.toggle('sel',m==='motion');$('#explode').classList.toggle('sel',m==='explode');pos=0;materials();fit()}
$('#go').onclick=()=>dir?stop():run(1);$('#reverse').onclick=()=>run(-1);$('#slider').oninput=e=>{stop();set(e.target.value/1000)};$('#act').onclick=()=>switchMode('motion');$('#explode').onclick=()=>switchMode('explode');
$('#xray').onclick=()=>{ray=!ray;$('#xray').classList.toggle('sel',ray);materials();draw()};$('#reset').onclick=()=>{ray=false;$('#xray').classList.remove('sel');switchMode(mode);pick(0)};
const caster=new T.Raycaster();let down;r.domElement.onpointerdown=e=>down=[e.clientX,e.clientY];r.domElement.onclick=e=>{if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>5)return;const bb=v.getBoundingClientRect();caster.setFromCamera({x:2*(e.clientX-bb.left)/bb.width-1,y:1-2*(e.clientY-bb.top)/bb.height},cam);const hits=caster.intersectObjects(meshes,false);if(hits.length){let i=meshes.indexOf(hits[0].object);pick(i);btns[i].scrollIntoView({block:'nearest'})}};
if((K.startsWith('H63')||K==='R42')){$('#act').hidden=true;mode='explode';$('#explode').classList.add('sel')}
new ResizeObserver(resize).observe(v);pick(0);fit();window.viewer={set,stop,switchMode,meshes,parts:D.parts};if(location.hash==='#play')run(1)
