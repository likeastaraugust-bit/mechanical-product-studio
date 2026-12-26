;
(()=>{
'use strict'
const $=id=>document.getElementById(id),C=CAD, V=C.Vector3, M=C.Matrix4,rad=Math.PI/180
const canvas=document.querySelector('canvas'),stage=$('stage'),scene=new C.Scene()
const camera=new C.OrthographicCamera(-1,1,1,-1,.1,2400)
let renderer
try{renderer=new C.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})}
catch(e){$('help').hidden=false;return}
const orbit=new C.OrbitControls(camera,canvas)
orbit.minZoom=.33;orbit.maxZoom=14
const clamp=t=>Math.max(0,Math.min(1,t)),mix=(a,b,t)=>a+(b-a)*t
const ease=t=>(t=clamp(t),t*t*t*(t*(t*6-15)+10))
const step=(p,i)=>ease(p-i), vec=(a,b,t)=>a.map((x,i)=>mix(x,b[i],t))
const Q=name=>data.poses[name].angles, zero=Q('open').map(a=>a.map(()=>0))
const blend=(a,b,t)=>a.map((r,i)=>vec(r,b[i],t)),T=(...p)=>new M().makeTranslation(...p)
const sum=a=>a.reduce((a,b)=>a+b,0),stroke=q=>[...q.slice(0,4).map(sum),q[4][0],sum(q[4].slice(1))].map(d=>d*rad*4.5)
const world=(m,...v)=>new V(...v).applyMatrix4(m)
const materials={},items={},geos={},rows=data.parts.concat(data.extra),tip=r=>r.key&&r.key[0]==='D'
function light(x,y,z,c,w){
 const l=new C.DirectionalLight(c,w);l.position.set(x,y,z);scene.add(l);return l
}
scene.add(new C.HemisphereLight(0xeef7ff,0x80909c,1.03))
const key=light(-2,4,-4,0xfff8ee,2.55)
light(3,1,-2,0xb2deff,1.04);const fill=light(3,4,2,0xfff4ea,2.7)
renderer.shadowMap.enabled=true;renderer.shadowMap.type=1
for(const l of [key,fill]){
 l.position.multiplyScalar(65);l.target.position.set(0,79,0);scene.add(l.target)
 l.castShadow=true;l.shadow.mapSize.set(2048,2048)
 Object.assign(l.shadow.camera,{left:-155,right:155,top:155,bottom:-155,near:10,far:700})
 l.shadow.bias=-.00013;l.shadow.normalBias=.09;l.shadow.radius=2
}
light(-4,.2,3,0xb0dbff,1.32);light(0,-3,1,0xa4d1f5,.62)
const env=document.createElement('canvas');env.width=1024;env.height=512
const ctx=env.getContext('2d'),bg=ctx.createLinearGradient(0,0,0,512)
;['#c0d9ef','#132234','#3c5a71','#101721','#223543'].forEach((c,i)=>bg.addColorStop(i/4,c))
ctx.fillStyle=bg;ctx.fillRect(0,0,1024,512)
for(const [x,y,w,h,c] of [[75,106,96,255,'white'],[180,106,10,255,'#c8eeff'],[330,45,290,88,'#e5f4ff'],[708,143,60,206,'white'],[790,143,6,206,'white'],[339,300,180,17,'#9cdffd'],[905,140,50,170,'#ffd7a9']]){
 ctx.fillStyle=c;ctx.fillRect(x,y,w,h)
}
const environment=new C.CanvasTexture(env);environment.mapping=303;environment.colorSpace=C.SRGBColorSpace
scene.environment=environment
renderer.toneMapping=C.ACESFilmicToneMapping;renderer.toneMappingExposure=1.04
function metal(color,m=.58,r=.31){return new C.MeshStandardMaterial({color,metalness:m,roughness:r,envMapIntensity:1.25})}
for(const [k,g] of Object.entries(data.mesh)){
 const raw=C.unzlibSync(Uint8Array.from(atob(g.mesh),x=>x.charCodeAt(0))).slice()
 const h=geos[k]=new C.BufferGeometry()
 h.setAttribute('position',new C.BufferAttribute(new Float32Array(raw.buffer,0,g.n),3))
 h.setIndex(new C.BufferAttribute(new Uint32Array(raw.buffer,4*g.n),1));h.computeVertexNormals()
}
const edgeMat=new C.LineBasicMaterial({color:0x0b2133,opacity:.25,transparent:true,depthWrite:false})
const put=(m,a)=>{m.matrix.copy(a);m.matrixWorldNeedsUpdate=true}
for(const r of rows){
 const pin=r.key==='AX',arm=r.key&&r.limit
 let c=pin?'#ff9a32':r.id==='P'?'#31516a':arm?(tip(r)?'#3a7784':r.step===1?'#dbe7ee':'#94b9d2'):r.color
 const mat=materials[r.id]=metal(c,arm?.32:pin?.64:.6,arm?.34:.27)
 const h=geos[r.key||r.id],m=items[r.id]=new C.Mesh(h,mat)
 m.castShadow=m.receiveShadow=true;m.matrixAutoUpdate=false;m.userData=r;scene.add(m)
 if(arm||r.id==='P'||r.kind==='tray'||r.kind==='cover'){
  const line=new C.LineSegments(new C.EdgesGeometry(h,37),edgeMat)
  m.add(line)
 }
 const o=document.createElement('option');o.value=r.id;o.textContent=r.id+'　'+r.name;$('bom').appendChild(o)
}
// Lathe profiles run along X. All visible pen and cup geometry stays inside the checked cylinder.
function lathe(profile,color,group,m=.35,alpha=1,n=80){
 const pos=[],idx=[]
 for(const [x,r] of profile)for(let j=0;j<n;j++){
  const a=j*2*Math.PI/n;pos.push(x,r*Math.cos(a),r*Math.sin(a))
  if(pos.length/3>n){let i=pos.length/3-1,k=(j+1)%n-j+i;idx.push(i-n,k-n,i,k-n,k,i)}
 }
 const g=new C.BufferGeometry();g.setAttribute('position',new C.BufferAttribute(new Float32Array(pos),3));g.setIndex(idx);g.computeVertexNormals()
 const mat=metal(color,m,.23);mat.side=C.DoubleSide;mat.transparent=alpha<1;mat.opacity=alpha;mat.depthWrite=alpha===1
 const obj=new C.Mesh(g,mat);obj.position.set(...data.poses[group].prop.center);obj.visible=false;scene.add(obj);props.push([obj,group,alpha])
}
const props=[]
lathe([[-65.5,0],[-65,.45],[-61,1],[-55,4.42],[-54,4.5],[64,4.5],[65.5,3.8],[65.5,0]],'#e79626','pen')
for(const x of [-53,-50,41,58])lathe([[x,4.49],[x+.08,4.5],[x+1.5,4.5]],'#111a28','pen')
lathe([[-54,25.4],[-53,26],[51,26],[54,24],[54,0],[52,0],[52,23],[50,24],[-53,24],[-54,25.4]],'#58cde4','cup',.14,.35)
for(const x of [-53,47])lathe([[x,24],[x,26],[x+1.2,26],[x+1.2,24]],'#9df5ff','cup',.54,.84)
// Reusable geometry for route overlays, independent of the CAD parts.
const tubes=[]
let used=0
function tube(points,r,color){
 const N=9
 let ob=tubes[used++]
 if(!ob){
  const g=new C.BufferGeometry(),a=new Float32Array(96*N*3),idx=[]
  for(let i=1;i<96;i++)for(let j=0;j<N;j++){
   const p=i*N+j,q=i*N+(j+1)%N;idx.push(p-N,q-N,p,q-N,q,p)
  }
  g.setAttribute('position',new C.BufferAttribute(a,3));g.setIndex(idx)
  ob=new C.Mesh(g,new C.MeshBasicMaterial({color,side:C.DoubleSide}));ob.frustumCulled=false;scene.add(ob);tubes.push(ob)
 }
 ob.visible=true;ob.material.color.set(color)
 const g=ob.geometry,attr=g.attributes.position
 let n=new V(1,0,0)
 for(let i=0;i<points.length;i++){
  const p=points[i],d=points[Math.min(i+1,points.length-1)].clone().sub(points[Math.max(i-1,0)]).normalize()
  if(Math.abs(n.dot(d))>.96)n=new V(0,1,0)
  const v=new V().crossVectors(d,n).normalize();n=new V().crossVectors(v,d).normalize()
  for(let j=0;j<N;j++){
   let a=j*2*Math.PI/N,u=p.clone().addScaledVector(n,r*Math.cos(a)).addScaledVector(v,r*Math.sin(a))
   attr.setXYZ(i*N+j,u.x,u.y,u.z)
  }
 }
 g.setDrawRange(0,(points.length-1)*N*6);attr.needsUpdate=true
}
function route(path,r,color,shift){
 const p=path.map(x=>Array.isArray(x)?new V(...x):x)
 const smooth=[p[0]]
 for(let i=1;i<p.length-1;i++){
  const b=p[i],a=b.clone().lerp(p[i-1],.18),c=b.clone().lerp(p[i+1],.18)
  for(let k=0;k<=4;k++){let t=k/4;smooth.push(a.clone().lerp(b,t).lerp(b.clone().lerp(c,t),t))}
 }
 smooth.push(p.at(-1));tube(smooth,r,color)
 if(shift!==undefined){
  let d=0,next=9-shift%13
  for(let i=1;i<smooth.length;i++){
   const a=smooth[i-1],b=smooth[i],len=a.distanceTo(b)
   while(next<d+len){
    if(next>=d&&len>.02){const t=(next-d)/len;tube([a.clone().lerp(b,t),a.clone().lerp(b,Math.min(1,t+2.0/len))],r*1.53,'#efffff')}
    next+=13
   }
   d+=len
  }
 }
}
function wiring(W,mm){
 for(let i=0;i<6;i++){
  if(selected>=0&&selected!==i)continue
  const [x,y,z]=items['V'+(i+1)+'W'].userData.spin,s=Math.sign(x),X=[-33,-11,11,33][i],h=y+4.4
  const strands=[[x,h,z],[x,h,-29-i*.82],[s*(49+2*(i%3)),h,-29-i*.82]]
  const opposite=[],r=.39,cyan=i===4?'#d79bff':'#5bffde'
  if(i<4){
   strands.push([s*(49+2*(i%3)),h,14+i],[X,h,14+i],[X,74,10])
   opposite.push([X,74,-9])
   for(let j=1;j<=3;j++){
    const key='LRMI'[i]+j,M=W[key],end=j===3?[22,24,25,24][i]-5:items['LRMI'[i]+(j+1)].userData.offset[1]-8
    strands.push(world(M,0,2,7.4),world(M,0,end,7.4))
    opposite.push(world(M,0,2,-7.4),world(M,0,end,-7.4))
   }
  }else{
   strands.push([s*(49+2*(i%3)),h,13],[54,35,12],world(W.T1,i===4?-4:4,8,7.4))
   opposite.push([54,i===4?38:50,-8],world(W.T1,i===4?-4:4,8,-7.4))
   if(i===4){
    strands.push(world(W.T1,-4,20,7.4));opposite.push(world(W.T1,-4,20,-7.4))
   }else for(let j=2;j<=4;j++){
    strands.push(world(W['T'+j],0,3,7.7),world(W['T'+j],0,17,7.7))
    opposite.push(world(W['T'+j],0,3,-7.7),world(W['T'+j],0,17,-7.7))
   }
  }
  route(strands,r,cyan,mm[i]);route(opposite,.30,'#ffb865')
  for(let j=3;j<strands.length-1;j+=2){
   const p=strands[j],v=Array.isArray(p)?new V(...p):p
   tube([v.clone().add(new V(0,-.7,0)),v.clone().add(new V(0,.7,0))],.98,'#bbeef7')
  }
 }
}


let selected=-1,highlight='',hidden=false,film=false,aspect=1,span=260,invalid=true
let mode='drive',p=.515,dir=1,playing=false,currentQ=Q('open'),from=null,lastProp='',lastAlpha=0,auto=true
const modes=['open','curl','point','pinch','pen','cup','drive','pins','wire','macro','motor']
const names=['自然张开','四指屈曲','独立指向','拇食对指','笔杆接近','空杯环抱','背舱分解','食指装配','腱索路径','指尖间隙','食指电机组件']
const namesCh=['小指','无名指','中指','食指','对掌','拇屈']
const note=[
 '从机械零位到自然张开，保留不同的初始弯曲量。','四根长指各用一路驱动。拇指通过基关节对掌，另一路控制余下三节的屈曲。','食指伸直，其余三指收拢。长指的三关节按固定比例联动。','拇指有两路驱动。末端与食指最短距离 1.089 mm。','Ø9 × 131 mm 检查圆柱。终点食指间隙 0.402 mm，拇指 0.445 mm。未接触。','Ø52 × 108 mm 圆柱包络。终点五指间隙 0.600 至 0.604 mm，未进行带载抓取。',
 '依次退出锁紧件、抬起压盖、提取六组模块，再沿轴线分解。倒放查看回装。','单独显示掌架与食指。每段先对孔，再沿轴线插入销轴。倒放可逐级拆除。','青色为屈曲索，紫色为拇指对掌索，橙色为回位路径。白点随收线移动。点选下方通道可单独追踪。','放大观察最近点。黄色线段对应两块末节实体之间的最短距离。','沿 V4 轴线拆开八个分件。电机、编码器与减速器为同一机组的分段包络。点击各段查看名称。']
const steps={motor:['分离减速器与编码器','抽开芯轴与两端支承'],drive:['取下六颗锁紧件','沿法向抬盖','提出驱动模块','沿轴向分件'],pins:['近节对位','插入根销','中节对位','插入中销','末节对位','插入末销']}
const cameraSpec={
 open:[22,84,18,150,14,260],curl:[16,74,29,49,16,242],point:[12,86,25,22,10,255],
 pinch:[29,92,41,63,16,235],pen:[22,92,43,43,15,236],cup:[2,85,31,-57,12,239],
 drive:[4,53,-32,145,21,183],pins:[32,135,0,31,14,265],wire:[13,80,7,146,18,241],
 macro:[38,87,69,78,11,63],motor:[5,31.75,-17.5,151,19,83]
}
function position([x,y,z,yaw,pitch,sz],margin=true){
 const a=yaw*rad,b=pitch*rad
 orbit.target.set(x,y,z);camera.position.set(x+500*Math.sin(a)*Math.cos(b),y+500*Math.sin(b),z+500*Math.cos(a)*Math.cos(b))
 span=sz;project(margin);orbit.update()
}
function project(margin=true){
 const pad=film||!margin?1:aspect<.92?1.18:1.07
 const h=span*pad*Math.max(1,(mode==='drive'?1.13:.93)/aspect)/2,w=h*aspect,off=film?0:h*.074
 camera.left=-w;camera.right=w;camera.top=h-off;camera.bottom=-h-off;camera.updateProjectionMatrix()
}
function resize(){
 if(film)return
 const w=stage.clientWidth,h=stage.clientHeight
 aspect=w/h;renderer.setPixelRatio(Math.min(2,devicePixelRatio));renderer.setSize(w,h,false);project();invalid=true
}
function preset(k,t){
 let a=cameraSpec[k].slice()
 if(k==='motor')a=vec([4,31.75,-17.5,134,21,77],[10,31.75,-17.5,153,18,119],ease(t))
 if(k==='drive')a=vec([12,83,1,158,14,267],[5,70,-37,117,15,239],ease((t-.21)*2.05))
 if(k==='pins')a=vec([34,145,0,28,13,284],[35,127,0,39,15,157],ease(t))
 if(k==='macro')a=vec([42,91,42,65,12,185],a,ease((t-.32)/.67))
 return a
}
function offsets(r,t){
 const n=4*t
 if(r.id.startsWith('VLock'))return [0,0,-90*step(n,0)]
 if(r.id==='VLid')return [0,0,-57*step(n,1)]
 if(r.channel>=0||r.id.startsWith('VIO'))return [(r.id==='VIO1'?-34:r.id==='VIO2'?34:r.move[0])*step(n,3),0,-24*step(n,2)]
 return [0,0,0]
}
function finger(r,t){
 let j=Number(r.id[1]),n=t*6,y=0
 for(let k=0;k<j;k++)y+=21*(1-step(n,2*k))
 return [(r.key==='AX'?30:0)*(1-step(n,2*j-1)),y,0]
}
function path(k,t){
 const open=Q('open')
 if(k==='drive'||k==='motor')return [open,'',0]
 if(k==='pins')return [zero,'',0]
 if(k==='open')return [blend(zero,open,ease(t)),'',0]
 const prop=['pen','cup'].includes(k)
 return [blend(open,Q(k==='macro'?'pinch':k==='wire'?'curl':k),ease(prop?(t-.15)/.85:t)),prop?k:'',prop?ease(t/.15):0]
}
function render(k,t,manual,cam){
 used=0
 const [q,prop,alpha]=manual||path(k,t),W={},mm=stroke(q),drive=k==='drive',pinMode=k==='pins',wire=k==='wire'
 currentQ=q;lastProp=prop;lastAlpha=alpha
 for(const r of data.parts){
  const m=items[r.id],angle=r.limit?q[r.group][(r.step-1)/2]:0
  const a=W[r.id]=(W[r.parent]||new M()).clone().multiply(T(...r.offset)).multiply(new M().makeRotationZ(r.rz*rad)).multiply(new M().makeRotationY(r.twist*rad)).multiply(new M().makeRotationX(angle*rad))
  m.visible=k!=='motor'&&(!pinMode||r.id==='P'||r.group===3)
  put(m,pinMode&&r.group===3?T(...finger(r,t)).multiply(a):a)
 }
 for(const r of data.extra){
  const m=items[r.id],cap=r.id==='VLid'||r.id.startsWith('VLock')
  m.visible=k==='motor'?r.channel===3:!pinMode&&!(cap&&(wire||hidden))
  const a=drive?T(...offsets(r,t)):new M()
  if(k==='motor'&&r.channel===3){
   const dx=r.move[0],shift=dx<=12?dx*ease(2*t):12*ease(2*t)+(dx-12)*ease(2*t-1)
   a.makeTranslation(shift,0,0)
  }
  if(r.spin&&k!=='drive'&&k!=='motor')a.multiply(T(...r.spin)).multiply(new M().makeRotationX(mm[r.channel]/4)).multiply(T(...r.spin.map(x=>-x)))
  if(r.id.startsWith('VLock')&&drive){
   const j=Number(r.id.at(-1))-1,x=j<3?-41:41,y=[5,37.5,70][j%3]
   a.multiply(T(x,y,0)).multiply(new M().makeRotationZ(-4*Math.PI*ease(t*9))).multiply(T(-x,-y,0))
  }
  put(m,a)
 }
 for(const r of rows){
  const mat=materials[r.id],glow=r.id===highlight||selected>=0&&r.channel===selected
  mat.emissive.set(glow?'#146054':'#000000')
  const fade=wire&&(r.id==='P'||r.id==='VBase')
  mat.opacity=fade?.33:1;mat.transparent=fade;mat.depthWrite=!fade
 }
 for(const [m,key,a] of props){
  m.visible=key===prop&&alpha>0;m.material.opacity=alpha*a;m.material.transparent=m.material.opacity<1
 }
 if(wire){
  wiring(W,mm)
  for(let i=0;i<6;i++){
   const drum=items['V'+(i+1)+'W'],[x,y,z]=drum.userData.spin
   const circle=Array.from({length:7},(_,j)=>world(drum.matrix,x+Math.sign(x)*2.64,y+5.22*Math.cos(j*.065),z+5.22*Math.sin(j*.065)))
   tube(circle,.32,'#ffe7b0')
  }
 }
 if(k==='macro'&&t>=.997)tube([new V(37.79396,87.90913,68.30214),new V(37.90068,87.02236,68.92537)],.16,'#ffbe46')
 for(let i=used;i<tubes.length;i++)tubes[i].visible=false
 if(cam)position(cam)
 renderer.render(scene,camera)
 return mm
}
const counts=k=>steps[k]?.length||4
function describe(mm){
 const idx=modes.indexOf(mode),sequence=steps[mode],n=counts(mode),j=Math.min(n-1,Math.floor(p*n+1e-6))
 $('title').textContent=mode==='drive'&&dir===-1?'驱动回装':names[idx]
 $('modeTitle').textContent=['01　/　KINEMATICS','02　/　ASSEMBLY','03　/　TRANSMISSION','04　/　CLEARANCE'][idx<6?0:idx<8||idx===10?1:idx-6]
 $('desc').textContent=note[idx]
 $('time').value=Math.round(p*1000)
 $('play').textContent=playing?'暂停':p>=1&&dir>0?'重播':dir<0?'续放':'播放'
 $('meter').textContent=sequence?(dir>0?j+1:n-j)+' / '+n+'　'+(p===1&&dir>0||p===0&&dir<0?'已完成':dir<0&&mode==='drive'?['紧固背盖','对正背盖','放入模块','沿轴装合'][j]:dir<0?'反向 · '+sequence[j]:sequence[j]):mode==='macro'&&p>=.999?'1.089 mm':Math.round(100*p)+' %'
 $('rev').textContent=dir===1?'倒放':'正放'
 $('callout').hidden=!highlight||!items[highlight].visible
 if(highlight)$('callout').textContent=highlight+'   /   '+items[highlight].userData.name
 $('note').textContent=mode==='motor'?'手背视角从左至右为外支承、卷线轮、内支承、芯轴、减速器、电机、编码器与引线区。前四件共同形成支承和传动。':mode==='drive'?'托架保持在掌架上。六块银色圆筒为电机包络，深色段为减速器，橙色为卷线轮。':mode==='pins'?'Ø3 销轴沿 X 轴插入 Ø3.2 孔。未设计轴向防脱件。':'名义力臂 4.5 mm，卷绕半径 4 mm。收线量以机械零位为基准。'
 $('cover').disabled=['wire','pins','motor'].includes(mode)
 $('cover').textContent=hidden?'恢复舱盖':'隐藏舱盖'
 $('channels').querySelectorAll('button').forEach((b,i)=>{
  b.setAttribute('aria-pressed',selected===i);b.querySelector('i').style.width=(steps[mode]?0:mm[i]/16*100)+'%';b.querySelector('output').textContent=steps[mode]?'—':mm[i].toFixed(2)+' mm'
 })
 $('load').textContent=steps[mode]?'装拆视图不驱动卷轮。选择一路切换到传动演示。':selected<0?'点选一路查看传动路径，再点取消。':namesCh[selected]+' · 卷线轮 '+(mm[selected]/4/rad).toFixed(1)+'°，减速比 256∶1。'
 for(const [i,b] of Array.from(document.querySelectorAll('#actions button,#engineering button')).entries())b.setAttribute('aria-pressed',i===idx)
}
function inspect(id,lit=true){
 const r=items[id].userData
 $('bom').value=id;highlight=lit?id:''
 $('inspect').textContent=r.id+' · '+r.name+(r.key?'　/　'+r.key:'　/　候选结构')+(items[id].visible?'':' · 当前视图隐藏')
 const base='../sample/output/drawings/'+r.key
 $('docs').innerHTML=r.key?['pdf','dwg','dxf'].map(ext=>'<a target="_blank" href="'+base+'.'+ext+'">'+ext.toUpperCase()+'</a>').join(''):'<a href="drive.pdf" target="_blank">驱动总图</a><a href="interfaces.dxf" download>接口 DXF</a>'
 invalid=true
}
// Project annotations after each camera change. Keep the pickable scene unobstructed.
function labels(){
 const layer=$('leaders'),w=stage.clientWidth,h=stage.clientHeight
 let parts=[]
 if(mode==='motor'&&p>.58&&camera.zoom<=1.7){
  const set=w>680?[['B2','外支承'],['W','卷线轮'],['B1','内支承'],['S','芯轴'],['G','减速器'],['M','无刷电机'],['E','编码器'],['F','引线区']]:[['W','卷线轮'],['G','减速器'],['M','电机'],['E','编码器']]
  for(const [id,title] of set){
   const m=items['V4'+id]
   if(!m.geometry.boundingBox)m.geometry.computeBoundingBox()
   const v=m.geometry.boundingBox.getCenter(new V())
   if(id==='S')v.x=25.28
   parts.push([v.applyMatrix4(m.matrix).project(camera),title])
  }
  parts.sort((a,b)=>a[0].x-b[0].x)
 }else if(mode==='macro'&&p>=.999){
  parts.push([new V(37.8473,87.4657,68.6138).project(camera),'1.089 mm'])
 }
 let svg=''
 parts.forEach(([pt,title],i)=>{
  const x=(pt.x+1)*w/2,y=(1-pt.y)*h/2
  if(x<4||y<4||x>w-4||y>h-4)return
  const px=mode==='macro'?w*.24:w*(.125+.71*i/(parts.length-1))
  const py=mode==='macro'?h*.295:i%2===0?h*.666:h*.26
  const c=mode==='macro'?'#ffc98e':'#9ce8df'
  svg+='<path d="M'+x+' '+y+' L'+px+' '+(py+(i%2===0&&mode!=='macro'?-17:17))+'" stroke="'+c+'" fill="none" stroke-width="1.1"/><circle cx="'+x+'" cy="'+y+'" r="3" fill="'+c+'"/><rect x="'+(px-39)+'" y="'+(py-15)+'" width="78" height="30" rx="4" fill="#142c3e" stroke="#567483"/><text x="'+px+'" y="'+(py+5)+'" font-size="13" font-weight="550" text-anchor="middle" fill="'+c+'">'+title+'</text>'
 })
 layer.innerHTML=svg;layer.style.opacity=mode==='motor'?ease((p-.58)/.36):1
}
function refresh(){
 let state,view=auto?preset(mode,p):null
 if(from&&p<from.len){
  const u=ease(p/from.len)
  if(from.ret){state=[blend(from.q,Q('open'),ease(p/from.len*1.25)),from.prop,from.alpha*(1-ease((p/from.len-.8)*5))]}
  if(view)view=vec(from.view,preset(mode,from.ret?0:p),u)
 }else if(from?.ret){
  const t=from.len===1?1:clamp((p-from.len)/(1-from.len))
  state=path(mode,t);if(view)view=preset(mode,t)
 }
 const mm=render(mode,p,state,view)
 describe(mm);labels();invalid=false
}
function choose(k){
 const simple=!steps[mode]&&!steps[k]&&k!=='open'
 const ret=simple&&currentQ.some((r,i)=>r.some((a,j)=>Math.abs(a-Q('open')[i][j])>.0001))||simple&&lastAlpha>0
 const a=camera.position.clone().sub(orbit.target)
 const view=[...orbit.target.toArray(),Math.atan2(a.x,a.z)/rad,Math.asin(a.y/a.length())/rad,span/camera.zoom]
 while(view[3]-preset(k,0)[3]>180)view[3]-=360
 while(view[3]-preset(k,0)[3]<-180)view[3]+=360
 from=steps[k]||steps[mode]?null:{len:ret?.44:.26,ret,q:currentQ,prop:lastProp,alpha:lastAlpha,view}
 if(k==='open'&&!steps[mode]&&mode!=='open'){
  from={len:1,ret:true,q:currentQ,prop:lastProp,alpha:lastAlpha,view}
 }
 mode=k;hidden=false;selected=-1;highlight='';camera.zoom=1;auto=true;p=0;dir=1;playing=true
 refresh()
}
function seek(x){playing=false;p=clamp(x);refresh()}
const buttons=[...document.querySelectorAll('#actions button,#engineering button')]
buttons.forEach((b,i)=>b.onclick=()=>{
 if(i===11){choose('drive');p=1;dir=-1;refresh()}else choose(modes[i])
})
$('time').oninput=e=>seek(Number(e.target.value)/1000)
$('next').onclick=()=>seek((Math.floor(p*counts(mode)+.00001)+1)/counts(mode))
$('prev').onclick=()=>seek((Math.ceil(p*counts(mode)-.00001)-1)/counts(mode))
$('play').onclick=()=>{
 if(!playing&&((dir>0&&p>=1)||(dir<0&&p<=0)))p=dir>0?0:1
 playing=!playing;refresh()
}
$('rev').onclick=()=>{
 dir=dir<0?1:-1;if(dir<0&&p===0)p=1;if(dir>0&&p===1)p=0;playing=true;refresh()
}
$('reset').onclick=()=>{hidden=false;auto=true;camera.zoom=1;from=null;selected=-1;highlight='';dir=1;seek(0)}
$('cover').onclick=()=>{hidden=!hidden;refresh()}
$('bom').onchange=e=>{playing=false;inspect(e.target.value)}
for(const [i,name] of namesCh.entries()){
 const b=document.createElement('button');b.innerHTML='0'+(i+1)+' '+name+'<span><i></i></span><output></output>'
 b.onclick=()=>{
  if(mode!=='wire')choose('wire')
  selected=selected===i?-1:i;inspect('V'+(i+1)+'W',false);refresh()
 };$('channels').append(b)
}
for(const [id,a] of Object.entries({back:180,palm:0,side:90,iso:145}))$(id).onclick=()=>{
 auto=false;camera.zoom=1;let v=preset(mode,p);v[3]=a;v[4]=id==='iso'?18:0
 if(mode==='drive'&&id==='back')v[4]=27
 position(v);refresh()
}
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():stage.requestFullscreen?.()
orbit.addEventListener('start',()=>{auto=false})
orbit.addEventListener('change',()=>invalid=true)
let cursor
canvas.addEventListener('pointerdown',e=>cursor=[e.clientX,e.clientY])
canvas.addEventListener('pointerup',e=>{
 if(!cursor||Math.hypot(e.clientX-cursor[0],e.clientY-cursor[1])>4)return
 const r=canvas.getBoundingClientRect(),ray=new C.Raycaster()
 ray.setFromCamera({x:(e.clientX-r.left)*2/r.width-1,y:1-(e.clientY-r.top)*2/r.height},camera)
 const hit=ray.intersectObjects(Object.values(items).filter(x=>x.visible),false)[0]
 if(hit){inspect(hit.object.userData.id);playing=false}else highlight=''
 invalid=true
})
let now=0
function loop(ms){
 const dt=Math.min(.055,(ms-now)/1000);now=ms
 if(film)return
 if(playing){
  p=clamp(p+dir*dt/((mode==='pins'?7.8:mode==='motor'?4.2:mode==='drive'?6.4:mode==='macro'?3.6:mode==='wire'?4.2:2.35)*(from?.ret&&mode!=='open'?1.78:1)))
  if((dir===1&&p===1)||(dir===-1&&p===0))playing=false
  invalid=true
 }
 if(invalid)refresh();requestAnimationFrame(loop)
}
new ResizeObserver(resize).observe(stage);resize();refresh();inspect('V4M',false);window.ready=true;requestAnimationFrame(loop)
window.lab={choose,seek,get state(){return {mode,p,playing,dir,selected,q:currentQ,mm:stroke(currentQ),visible:rows.filter(r=>items[r.id].visible).length}}}


/*FILM*/
})()
