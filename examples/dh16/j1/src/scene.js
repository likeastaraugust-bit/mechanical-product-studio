;
(()=>{
'use strict'
const $=id=>document.getElementById(id),C=CAD, V=C.Vector3, M=C.Matrix4,rad=Math.PI/180
const canvas=document.querySelector('canvas'),stage=$('stage'),scene=new C.Scene()
const camera=new C.OrthographicCamera(-1,1,1,-1,.1,2400)
let renderer
try{renderer=new C.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})}
catch(e){$('stub').hidden=false;return}
const orbit=new C.OrbitControls(camera,canvas)
orbit.minZoom=.33;orbit.maxZoom=14
const clamp=t=>Math.max(0,Math.min(1,t)),mix=(a,b,t)=>a+(b-a)*t
const ease=t=>(t=clamp(t),t*t*t*(t*(t*6-15)+10))
const step=(p,i)=>ease(p-i), vec=(a,b,t)=>a.map((x,i)=>mix(x,b[i],t))
const world=(m,...v)=>new V(...v).applyMatrix4(m)
const items={},geos={},rows=data.parts,T=(...p)=>new M().makeTranslation(...p),R=a=>new M().makeRotationX(a*rad)
function light(x,y,z,c,w){
 const l=new C.DirectionalLight(c,w);l.position.set(x,y,z);scene.add(l);return l
}
scene.add(new C.HemisphereLight(0xeef7ff,0x80909c,1.03))
const key=light(-2,4,-4,0xfff8ee,2.55)
light(3,1,-2,0xb2deff,1.04);const fill=light(3,4,2,0xfff4ea,2.7)
renderer.shadowMap.enabled=true;renderer.shadowMap.type=1
for(const l of [key,fill]){
 l.position.multiplyScalar(65);l.target.position.set(0,0,0);scene.add(l.target)
 l.castShadow=true;l.shadow.mapSize.set(2048,2048)
 Object.assign(l.shadow.camera,{left:-155,right:155,top:155,bottom:-155,near:10,far:700})
 l.shadow.bias=-.00013;l.shadow.normalBias=.022;l.shadow.radius=2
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

const cfg=data.cfg, max=cfg.motion.bend_deg
const arm=r=>['mount','context','digit'].includes(r.group),cursorKeys=['STATOR','SUN','SHELL','IF3','FIXEAR']
for(const r of rows){
 const c=r.group==='context'?'#627988':r.id==='IF3'?'#73d9cd':r.color
 const ob=items[r.id]=new C.Mesh(geos[r.id],metal(c,arm(r)?.33:.59,arm(r)?.37:.29))
 ob.userData=r;ob.matrixAutoUpdate=false;ob.castShadow=ob.receiveShadow=true
 scene.add(ob)
 if(['IF3','P3','FIXEAR','CARRIER','FLANGE'].includes(r.id))ob.add(new C.LineSegments(new C.EdgesGeometry(ob.geometry,36),edgeMat))
}
// The small viewport shares CAD buffers and materials. Only the axial spacing
// and the precut CAD solids differ from the assembled hand.
const motorScene=new C.Scene(),motorCamera=camera.clone(),motorParts={}
motorScene.environment=environment
for(const l of scene.children.filter(o=>o.isLight)){
 const copy=l.clone();copy.castShadow=false;motorScene.add(copy)
}
const inSection=r=>!arm(r)&&!/^W[2-5]$/.test(r.id)
for(const r of rows.filter(inSection)){
 const id=r.id,m=motorParts[id]=items[id].clone()
 m.geometry=geos['slice_'+id]||geos[id]
 motorScene.add(m)
}
motorCamera.position.set(140,76,305);motorCamera.lookAt(0,0,0)
const routes=['section','gear','explode','hand','install']
function fromHash(){
 const i=routes.indexOf(location.hash.slice(1))
 return i<0?3:i
}
const reduce=matchMedia('(prefers-reduced-motion: reduce)')
let mode=fromHash(),p=mode===2||mode===4?0:.18,dir=1,playing=!reduce.matches,auto=true,labels=true,aspect=1,dirty=true,speed=1,selected='',closed=false,movie=false
const titles=['同轴传动剖视','行星轮系','模组分解','整手屈伸','在掌架上装配']
const notes=[
 ['从转子到指根','沿轴向拉开驱动、减速和输出三组零件。观察铜色绕组内的磁极、太阳轮与绿色输出法兰。','剖视为观察留白，三个功能段沿轴向错开。点击「合壳」看真实装配尺寸。'],
 ['齿圈固定 · 速比 4∶1','中央太阳轮 18 齿，外齿圈 54 齿。三枚 18 齿行星轮绕太阳轮公转，行星销把运动传给输出架。','亮点标记各轮自身的转角。青色虚线连接三根销轴，代表输出架的姿态。'],
 ['沿轴线查看 51 件','从固定端盖到输出法兰，分组展开电控、转子、定子、齿轮和支承。外壳剖开，便于辨认内部结构。','分解图表达零件层次，不代表生产拆卸次序。按「倒放」查看合拢。'],
 ['单轴驱动 · 食指根部','同轴电机已装入掌架。绿色近节随法兰转动，食指中节和末节保持伸直，其余四指不动。','小窗将电机、齿轮和输出端沿轴向分开，角度与整手同步。点击小窗放大，暂停后切换视图可对照同一姿态。'],
 ['先在掌外完成预装','中指会挡住固定侧锁件。先把耳座和食指接到模组上，再把整组移向插座，最后沿 Z 轴插入横销。','拆装在零位进行。锁件简化，未设计横销止退和工具净空。']
]
const order=['两侧耳板分别就位','装入两侧共六枚锁件','整组向掌架横移 32 mm','插舌沿掌面送入 28 mm','两枚横销沿 Z 轴装入']
const states=['固定','输入轴 · 4 倍','随法兰转动','公转及反向自转']
const viewSpecs=[[0,0,0,28,15,36],[2.4,0,0,84,4,25],[-8,0,0,20,13,74],[-21,5,6,49,16,204],[13,20,1,24,14,134]]
const viewWidth=[44,23,91,128,145]
const timeline=()=>[cfg.motion.cycle_s,8.5,5.6,cfg.motion.cycle_s,10][mode]
function position(v,film=false){
 const [x,y,z,yaw,elev]=v,a=yaw*rad,b=elev*rad
 orbit.target.set(x,y,z)
 camera.position.set(x+370*Math.sin(a)*Math.cos(b),y+370*Math.sin(b),z+370*Math.cos(a)*Math.cos(b))
 orbit.update()
}
let span=40,handBox,motorBox
function boxOf(id){
 const b=$(id).getBoundingClientRect(),s=stage.getBoundingClientRect()
 return {x:b.left-s.left,y:b.top-s.top,w:b.width,h:b.height}
}
function updateLayout(){
 const paired=mode===3
 stage.toggleAttribute('data-hand',paired)
 if(paired){
  handBox=boxOf('handArea')
  motorBox=boxOf('motorArea')
  const ratio=motorBox.w/motorBox.h,h=Math.max(23,42/ratio)
  Object.assign(motorCamera,{left:-h*ratio/2,right:h*ratio/2,top:h/2,bottom:-h/2})
  motorCamera.updateProjectionMatrix()
 }
}
function projection(){
 if(!movie&&mode===3){
  // Use an off-centre frustum so the orbit and raycaster still use the full canvas.
  const {x,y,w,h}=handBox,scale=Math.max(span/h,viewWidth[3]/w)
  camera.left=-w*scale/2;camera.right=w*scale/2
  camera.top=h*scale/2;camera.bottom=-h*scale/2
  camera.setViewOffset(w,h,-x,-y,stage.clientWidth,stage.clientHeight)
  return
 }
 if(camera.view?.enabled)camera.clearViewOffset()
 let h=movie?span:Math.max(span,viewWidth[mode]/aspect)
 if(!movie&&stage.clientWidth<630)h*=1.1
 const y=movie?0:h*(stage.clientWidth<650?.08:.025)
 camera.top=h/2-y;camera.bottom=-h/2-y;camera.left=-h*aspect/2;camera.right=h*aspect/2
 camera.updateProjectionMatrix()
}
function resize(){
 if(movie)return
 const w=stage.clientWidth,h=stage.clientHeight
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));renderer.setSize(w,h,false);aspect=w/h;updateLayout();projection();dirty=true
}
function mountStep(r,t){
 const id=r.id,n=5*(1-t),ear=12*step(n,4),screw=5.5*step(n,3)
 if(id==='P3'||r.group==='context')return [0,0,0]
 if(id==='Z1'||id==='Z2')return [0,0,20*step(n,0)]
 let x=32*step(n,2),y=28*step(n,1)
 if(id==='FIXEAR'||/^K[123]$/.test(id))x-=ear+(id[0]==='K'?screw:0)
 if(r.group==='digit'||id==='IF3'||/^U[123]$/.test(id))x+=ear+(id[0]==='U'?screw:0)
 return [x,y,0]
}
function angleAt(k,u){return k===2||k===4?0:u*max}
const ratios={input:4,planet:-2,output:1,fixed:0}
function stageOffset(r){
 if(r.id==='CAP')return -8
 if(r.group==='sensor')return -6
 if(r.group==='motor'||r.id==='SHELL')return -3.8
 if(r.group==='gear')return 0
 return r.id==='FLANGE'?8:4.3
}
function drawPair(){
 const width=stage.clientWidth,height=stage.clientHeight
 renderer.clear()
 renderer.setScissorTest(true)
 renderer.setScissor(0,0,handBox.w,height)
 renderer.render(scene,camera)
 for(const [id,m] of Object.entries(motorParts)){
  const part=items[id]
  put(m,T(stageOffset(part.userData),0,0).multiply(part.matrix))
 }
 const {x,y,w,h}=motorBox
 renderer.setViewport(x,height-y-h,w,h)
 renderer.setScissor(x,height-y-h,w,h)
 renderer.render(motorScene,motorCamera)
 renderer.setScissorTest(false)
 renderer.setViewport(0,0,width,height)
}
function draw(k,u,cam=null,shut=false){
 const a=angleAt(k,u)
 for(const r of rows){
  const id=r.id,m=items[id],slice=geos['slice_'+id]
  const cut=(k===0&&!shut||k===2)
  let visible=k>=3||!arm(r)
  if(k===1)visible=r.group==='gear'||id.startsWith('PIN')||id==='SHAFT'
  if(k===0&&!shut)visible=inSection(r)
  m.visible=visible
  if(!visible)continue
  m.geometry=slice&&cut&&(k===0||id==='SHELL'||id==='STATOR')?slice:geos[id]
  const mat=m.material
  mat.emissive.set(!movie&&selected===id?'#975527':'#000000')
  let tr=new M()
  if(k===0&&!shut)tr=T(stageOffset(r),0,0)
  if(k===2)tr=T((id==='SHELL'?-45:r.dx)*u,0,0)
  if(k===4)tr=T(...mountStep(r,u))
  if(r.motion==='planet'){
   const phi=(Number(id[2])-1)*120*rad,y=4.5*Math.cos(phi),z=4.5*Math.sin(phi)
   tr.multiply(R(a)).multiply(T(0,y,z)).multiply(R(-3*a)).multiply(T(0,-y,-z))
  }else if(a&&r.motion!=='fixed')tr.multiply(R(a*ratios[r.motion]))
  put(m,tr)
 }
 if(cam){span=cam[5];position(cam);projection()}
 if(k===3&&!movie)drawPair()
 else renderer.render(scene,camera)
}
function projectionOf(id,at){
 const m=items[id]
 if(!m.visible)return null
 if(!m.geometry.boundingBox)m.geometry.computeBoundingBox()
 const p=at?new V(...at):m.geometry.boundingBox.getCenter(new V())
 p.applyMatrix4(m.matrix).project(camera)
 return [(p.x+1)/2,(1-p.y)/2]
}
function track(){
 const w=stage.clientWidth,h=stage.clientHeight
 let markup=''
 if(!labels){$('anno').innerHTML='';return}
 function marker(id,at,color){
  const pt=projectionOf(id,at)
  if(!pt)return []
  const x=pt[0]*w,y=pt[1]*h
  markup+='<circle cx="'+x+'" cy="'+y+'" r="4.5" fill="'+color+'" stroke="#102439" stroke-width="1.4"/>'
  return [x,y]
 }
 if(mode===1){
  const pts=[]
  for(let i=0;i<3;i++){
   const a=120*rad*i,y=4.5*Math.cos(a),z=4.5*Math.sin(a)
   pts.push(marker('PIN'+(i+1),[5.33,y,z],'#7df7dd').join(','))
   marker('PL'+(i+1),[3.8,y+1.51*Math.cos(a),z+1.51*Math.sin(a)],'#0d4769')
  }
  marker('SUN',[3.8,1.63,0],'#fff6c7')
  markup='<polygon points="'+pts.join(' ')+'" stroke="#86e7d3" stroke-width="1.4" fill="none" stroke-dasharray="5 5"/>'+markup
 }
 let tags=[
  closed?[['CAP','固定端'],['SHELL','主壳体',[0,6,6]],['FLANGE','输出法兰']]:
  [['PCB','反馈板',[-7.5,3,3]],['HUB','八极转子',[-2.5,0,0]],['SUN','太阳轮'],['CARRIER','行星架',[4.9,-4,3]],['FLANGE','输出法兰',[9.5,2,4]]],
  [['RING','固定齿圈',[3,5.3,5.3]],['SUN','太阳轮',[3,0,0]],['PL1','行星轮']],
  [['SHELL','壳体'],['PCB','驱动板'],['STATOR','定子'],['HUB','转子'],['SUN','齿轮组'],['FLANGE','法兰']],
  [['P3','掌架',[-25,-40,0]],['IF3','食指近节',[0,23,0]]],
  [['Z1','横销'],['FIXEAR','固定耳'],['SHELL','模组',[0,0,9]],['IF3','输出耳',[12,0,0]]]
 ][mode]
 if(mode===2&&p<.55)tags=[['SHELL','主壳体'],['FLANGE','法兰']]
 if(mode===3){
  const [u,v]=projectionOf('FLANGE',[9.5,0,0]),x=w*u,y=h*v
  if(x>0&&x<handBox.w&&y>0&&y<h){
   const end=motorBox.x
   markup+='<path d="M '+x+' '+y+' H '+end+'" stroke="#ffca82" stroke-dasharray="4 4"/><circle cx="'+x+'" cy="'+y+'" r="5" fill="#ffc480" stroke="#112332" stroke-width="1.5"/>'
  }
  if(handBox.w<360)tags=[]
 }
 if(w<620)tags=tags.filter((_,i)=>i===0||i===tags.length-1)
 const pts=tags.map(([id,title,v])=>[projectionOf(id,v),title]).filter(r=>r[0]).sort((a,b)=>a[0][0]-b[0][0])
 pts.forEach(([[u,v],title],i)=>{
  const x=w*u,y=h*v
  if(u<0||u>1||v<0||v>1)return
  let tx=w*(.11+.78*i/Math.max(1,pts.length-1)),ty=i%2===0?h*.715:h*.205
  if(w<620){tx=w*(i?.79:.21);ty=h*(i?.21:.68)}
  if(mode===1){tx=i===0?.13*w:.86*w;ty=(i===0?.57:i===1?.4:.64)*h}
  if(mode===3){
   if(x>handBox.w)return
   tx=title==='掌架'?handBox.w*.17:handBox.w*.81
   ty=handBox.y+handBox.h*(title==='掌架'?.74:.21)
  }
  const col='#9ddaeb'
  markup+='<path d="M '+x+' '+y+' L '+tx+' '+ty+'" stroke="'+col+'" stroke-opacity=".86" fill="none"/><circle cx="'+x+'" cy="'+y+'" r="3" fill="#ffc480"/><rect x="'+(tx-40)+'" y="'+(ty-15)+'" width="80" height="30" fill="#122b3bed" stroke="#527185" rx="5"/><text text-anchor="middle" font-size="13" x="'+tx+'" y="'+(ty+5)+'" fill="#dff5ff">'+title+'</text>'
 })
 $('anno').innerHTML=markup
}


function camFor(k,t){
 let spec=viewSpecs[k].slice()
 if(k===4)spec=vec([19,23,5,24,21,124],[-4,-4,5,26,14,106],ease(t))
 return spec
}
const indexOf=(k,s)=>Math.min(k-1,Math.floor(k*clamp(s)))
let mark=''
function refresh(){
 draw(mode,p,auto?camFor(mode,p):null,closed)
 track()
 const a=angleAt(mode,p),name=['SECTION','PLANETARY','EXPLODED','FLEXION','INSTALL'][mode]
 $('headingText').textContent=mode===0&&closed?'合壳状态':titles[mode]
 $('score').textContent=mode===3?'J1  /  仅食指根部单轴  ·  演示 0°–'+max+'°':'0'+(mode+1)+'   /   '+name+'    ·    J1'
 $('time').value=p*1000
 $('input').textContent=(4*a).toFixed(1)+'°'
 $('output').textContent=a.toFixed(1)+'°'
 if(mode===3){
  $('motorIn').textContent=$('input').textContent
  $('motorOut').textContent=$('output').textContent
 }
 $('finger').setAttribute('transform','rotate('+a+')')
 $('position').textContent=mode===4?(indexOf(5,p)+1)+' / 5　'+(dir<0?['分离两侧耳板','退出锁件','移出掌架','抽出插舌','拔出横销'][indexOf(5,p)]:order[indexOf(5,p)]):mode===2?'分解 '+Math.round(100*p)+' %':'输出 '+a.toFixed(1)+'°'
 $('lesson').textContent=notes[mode][0]
 $('guide').textContent=closed&&mode===0?'固定壳体与绿色输出法兰同轴。壳体外径 18 mm，模组总长 19 mm。':notes[mode][1]
 $('tip').textContent=notes[mode][2]
 $('play').textContent=playing?'暂停':'播放'
 $('reverse').textContent=dir>0?'倒放':'正放'
 $('cap').hidden=mode!==0
 $('cap').textContent=closed?'剖开':'合壳'
 $('miniText').textContent=mode===4?'装配零位':mode===2?'分解零位':'同步侧视'
 $('labels').setAttribute('aria-pressed',labels)
 document.querySelectorAll('#modes button').forEach((b,i)=>b.setAttribute('aria-pressed',i===mode))
 const key=mode+'-'+closed
 if(key!==mark){
  const choices=rows.filter(r=>items[r.id].visible)
  $('parts').replaceChildren(...choices.map(r=>new Option(r.id+'　'+r.name,r.id)))
  mark=key
  inspect(items[cursorKeys[mode]].visible?cursorKeys[mode]:choices[0].id,false)
 }
 dirty=false
}
function inspect(id,focus=true){
 selected=focus?id:''
 $('parts').value=id
 const r=items[id].userData
 for(const m of Object.values(items))m.material.emissive.set(m.userData.id===selected?'#975527':'#000000')
 $('detail').textContent=r.name+'　/　'+states[['fixed','input','output','planet'].indexOf(r.motion)]
 $('pick').textContent=focus?id+'  ·  '+r.name:''
 dirty=true
}
function use(i,syncURL=true){
 const stay=[0,1,3].includes(i)&&[0,1,3].includes(mode)
 if(!stay)p=0
 mode=i;dir=1;auto=true;camera.zoom=1;closed=false;selected=''
 if(!stay)playing=!reduce.matches
 if(syncURL)history.replaceState(null,'','#'+routes[i])
 if(window.parent!==window)window.parent.postMessage({type:'mps:mode',mode:routes[i]},'*')
 updateLayout()
 mark='';refresh()
}
window.addEventListener('hashchange',()=>use(fromHash(),false))
$('cutaway').onclick=()=>use(0)
function seek(t){playing=false;p=clamp(t);refresh()}
document.querySelectorAll('#modes button').forEach((b,i)=>b.onclick=()=>use(i))
$('parts').onchange=e=>{playing=false;inspect(e.target.value)}
$('time').oninput=e=>seek(+e.target.value/1000)
$('play').onclick=()=>{
 if(!playing){if(p>=1&&dir===1)p=0;if(p<=0&&dir===-1)p=1}
 playing=!playing;refresh()
}
$('reverse').onclick=()=>{dir=-dir;if(p===0&&dir<0)p=1;else if(p===1&&dir>0)p=0;playing=true;refresh()}
$('prev').onclick=()=>seek((Math.ceil(p*5-.0001)-1)/5)
$('next').onclick=()=>seek((Math.floor(p*5+.0001)+1)/5)
$('rate').onchange=e=>speed=parseFloat(e.target.value)
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():stage.requestFullscreen?.()
$('labels').onclick=()=>{labels=!labels;refresh()}
$('cap').onclick=()=>{closed=!closed;selected='';refresh()}
$('auto').onclick=()=>{auto=true;camera.zoom=1;refresh();if(mode===1){auto=false;position([2.4,0,0,53,16,25]);refresh()}}
for(const [id,az,el] of [['face',0,0],['end',90,0]])$(id).onclick=()=>{
 const spec=camFor(mode,p);spec[3]=az;spec[4]=el
 auto=false;camera.zoom=1;position(spec);refresh()
}
orbit.addEventListener('start',()=>auto=false)
orbit.addEventListener('change',()=>dirty=true)
let down=null
canvas.addEventListener('pointerdown',e=>down=[e.clientX,e.clientY])
canvas.addEventListener('pointerup',e=>{
 if(!down||Math.hypot(e.clientX-down[0],e.clientY-down[1])>4)return
 const b=canvas.getBoundingClientRect(),r=new C.Raycaster()
 r.setFromCamera({x:(e.clientX-b.left)*2/b.width-1,y:1-(e.clientY-b.top)*2/b.height},camera)
 if(mode===3&&e.clientX-b.left>handBox.w)return
 const hit=r.intersectObjects(Object.values(items).filter(m=>m.visible),false)[0]
 if(hit){playing=false;inspect(hit.object.userData.id)}
 else inspect($('parts').value,false)
})
let last=performance.now()
function pulse(t){
 if(movie)return
 const dt=clamp((t-last)/100)/10;last=t
 if(playing){
  if(mode===4)p=clamp(p+dir*speed*dt/timeline())
  else{
   const u=Math.acos(Math.min(1,Math.max(-1,1-2*p)))/Math.PI
   p=(1-Math.cos(Math.PI*clamp(u+dir*speed*dt*(mode===2?1:2)/timeline())))/2
  }
  if((dir===1&&p===1)||(dir===-1&&p===0)){
   if([0,1,3].includes(mode))dir=-dir
   else playing=false
  }
  dirty=true
 }
 if(dirty)refresh()
 requestAnimationFrame(pulse)
}
new ResizeObserver(resize).observe(stage)
resize();refresh();window.ready=true
const matrices=objects=>Object.fromEntries(Object.entries(objects).map(([id,m])=>[id,m.matrix.toArray()]))
window.lab={use,seek,get state(){return {mode,p,playing,dir,angle:angleAt(mode,p),selected,visible:rows.filter(r=>items[r.id].visible).length,world:matrices(items),section:mode===3?matrices(motorParts):null}}}
requestAnimationFrame(pulse)
/*MOVIE*/
})()

