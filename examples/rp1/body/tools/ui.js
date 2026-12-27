const $=s=>document.getElementById(s),d2r=180/Math.PI,deg=v=>(v*d2r).toFixed(1)+'°'
let mode='pose',direction=1,curr=0,dirty=true,group='右臂'
const modes={
pose:['01  /  运动链','28 轴整机','选择关节并拖动角度。橙色为选中连杆，红线标出转轴。累计调节可组合姿态。','关节限位仅取自 URDF。手动姿态未做实时碰撞检查。'],
explode:['02  /  结构分解','连杆分级拆装','以骨盆为固定基准，沿关节链分开外观模块。反向播放可看复装。','分离方向用于识别父子关系。没有拆分线束、紧固件或减速器内部。'],
walk:['03  /  双足运动','交替步态','采用跟随骨盆的观察坐标，支撑脚相对地面保持位置，摆动脚交替抬高。','运动学示意。未验证动态平衡、足底摩擦、驱动力或实机行走。'],
work:['04  /  工位 I1','左扶套，右插轴','底板定位轴套。左夹具水平扶套，右夹具沿 −Z 送入阶梯轴，到肩面贴合即停止。','夹持器与支柱为示意件。未验证真实法兰、负载、夹持力和精密插装。'],
tour:['05  /  连续演示','整机导览','36 秒循环演示。暂停后可自行调整视角，切换其他模式即可逐项研究。','演示基于关节运动学。无实测轨迹，不可用于直接控制实机。']
}
function partOptions(g){
 group=g;$('parts').innerHTML=J.filter(j=>j.group===g).map(j=>'<option value="'+j.i+'">'+j.id+'　'+j.label+'</option>').join('')
 Array.from($('groups').children).forEach(b=>b.classList.toggle('on',b.innerText===g))
}
function detail(rows){$('details').innerHTML=rows.map(x=>'<dt>'+x[0]+'</dt><dd>'+x[1]+'</dd>').join('')}
function pick(i){
 const j=J[i];if(!j)return
 selected=i;partOptions(j.group);$('parts').value=i
 $('jointname').textContent=j.joint||j.link;$('jname').textContent=j.label
 let val=0
 if(i){
  const lo=j.limits[0],hi=j.limits[1];$('lo').textContent=deg(lo);$('hi').textContent=deg(hi)
  $('angle').min=lo;$('angle').max=hi;val=(curAngles[i-1]-lo)/(hi-lo)
 }
 $('slide').hidden=!i||mode!=='pose'
 if(mode==='pose'){
  t=val;$('timeline').disabled=!i;$('play').disabled=!i;$('reverse').disabled=!i
 }
 paint();dirty=true
}
function setTime(f){
 t=Math.min(1,Math.max(0,f))
 if(mode==='pose'&&selected>0){
 let j=J[selected];curAngles[selected-1]=j.limits[0]+t*(j.limits[1]-j.limits[0])
 }dirty=true
}
function preset(dir,kind='normal'){
 if(mode==='tour'){playing=false;dirty=true;refresh()}
 const em=phase==='explode',work=phase==='work'
 let target=em?[90,0,-252]:work?[95,0,85]:[25,0,-105],height=em?2810:work?1070:1550
 if(kind==='focus'){
  if(work){target=[255,-15,-24];height=291;dir=[1,-.29,.29]}
  else if(selected>=0){
   const j=J[selected];target=new V(...j.pivot.map((p,k)=>(j.box[0][k]+j.box[1][k])/2-p)).applyMatrix4(W[selected]).toArray();height=2.25*Math.max(138,...j.box[0].map((v,k)=>j.box[1][k]-v))
  }
 }
 setView(dir||(em?[1,-.36,.17]:work?[1,-.71,.21]:[1,-.67,.24]),target,height)
 renderer.render(scene,camera)
}
function setMode(m,play=false){
 if(location.hash!=='#'+m)history.replaceState(null,'','#'+m);
 if(window!==parent)parent.postMessage({type:'mps:mode',mode:m},'*');
 mode=phase=m;playing=play;t=0;direction=1;dirty=true;curAngles.fill(0)
 const [l,h,hint,warn]=modes[m]
 for(let [el,s] of [['label',l],['heading',h],['hint',hint],['warning',warn]])$(el).textContent=s
 Array.from($('nav').children).forEach(b=>b.classList.toggle('on',b.dataset.mode===m))
 for(let id of ['timeline','play','reverse'])$(id).disabled=false
 $('selector').hidden=$('joint').hidden=m==='tour'||m==='work'||m==='walk'
 $('steps').innerHTML=''
 const marks={pose:[],explode:[['原位',0],['双臂',1/3],['躯干与腿',2/3],['全部',1]],walk:[['左脚抬起',.25],['右脚抬起',.75]],work:[['扶套',.15],['对孔',.57],['贴合',1]],tour:[['拆装',3/36],['步态',16/36],['插轴',23/36]]}
 for(let [s,n] of marks[m]){
  const b=document.createElement('button');b.textContent=s
  b.onclick=()=>{playing=false;setTime(n)};$('steps').appendChild(b)
 }
 $('steps').hidden=!marks[m].length
 $('focus').hidden=m==='tour'||m==='walk'
 selected=-1;paint()
 if(m==='pose')pick(26)
 if(m==='explode'){pick(14);selected=-1;paint();$('joint').hidden=true;$('parts').selectedIndex=-1}
 if(m!=='tour')preset()
 refresh()
}
function refresh(){
 let q,s,read,cap,body
 if(mode==='tour'){
  s=movie(t*duration);read=(t*36).toFixed(1)+' s';cap=s.headline;body=s.detail
  detail([['章节',s.step+' / 04'],['当前',s.focus],['导览','36 s']])
 }else{
  q=frame(mode,t)
  if(mode==='pose'||mode==='explode'){
   let j=J[selected]
   if(j){
    $('joint').hidden=false
    let value=selected?q[selected-1]:0;$('angle').value=value;$('value').textContent=selected?deg(value):'固定'
    detail([['父级',j.parent!=null?J[j.parent].id+' '+J[j.parent].label:'参考坐标'],['连杆质量',j.m.toFixed(3)+' kg'],['局部转轴',j.axis?j.axis.map(x=>Number(x.toFixed(3))).join('  /  '):'—'],['上游网格',j.visual.length+' 个']])
   }else detail([['连杆数','29'],['根实例','R00 骨盆基座']])
   if(mode==='pose'){
    read=selected>0?deg(q[selected-1]):'固定'
    cap='上游外观零位包络'
    body='深 481.9 × 宽 448.0 × 高 1321.3 mm。质量参数合计 40.726 kg。'
   }else{
    read=(t*100).toFixed(0)+' %';cap=t===0?'原始装配位':t<=.33334?'01　分开双臂':t<=.6667?'02　分离躯干与双腿':'03　展开各肢段'
    body='浅蓝线从父级连接位置指向子级转轴。选中连杆后可局部放大。'
   }
  }else if(mode==='work'){
   read=q[31].toFixed(1)+' mm';cap=t<.15?'合拢左指':q[31]>25?'对中，准备入孔':q[31]>.001?'细端进入轴套':'轴肩贴合，端部留 3 mm'
   body='抓持中心到腕端面暂按 125 mm。夹爪图形仅表示开合和进给方向。'
   detail([['下降余程',read],['理想入孔深度',Math.max(0,25-q[31]).toFixed(1)+' mm'],['左扶套中心','Z 24 mm'],['右夹持中心','Z '+(43+q[31]).toFixed(1)+' mm'],['名义直径差','0.04 mm']])
  }else{
   read=(2*t).toFixed(2)+' s';cap=t<.5?'左腿摆动，右腿支撑':'右腿摆动，左腿支撑'
   body='双足交替。足底目标抬高 58 mm，单步推进 90 mm，完整周期 2 秒。'
   detail([['左膝',deg(q[3])],['右膝',deg(q[9])],['左足抬升',Math.max(0,W[6].elements[14]-J[6].pivot[2]).toFixed(1)+' mm'],['右足抬升',Math.max(0,W[12].elements[14]-J[12].pivot[2]).toFixed(1)+' mm']])
  }
 }
 $('badge').textContent=mode==='pose'?J[selected].id+'  ·  '+J[selected].label+'  /  '+read:cap
 $('ct').textContent=cap;$('desc').textContent=body;$('read').textContent=read
 $('timeline').value=t;$('play').textContent=playing?'暂停':'播放';$('reverse').textContent=direction===1?'正向':'反向'
 dirty=false
}
for(let g of ['中轴','左臂','右臂','左腿','右腿']){
 let b=document.createElement('button');b.textContent=g;b.onclick=()=>{playing=false;pick(J.find(j=>j.group===g).i)};$('groups').appendChild(b)
}
$('parts').onchange=e=>{playing=false;pick(+e.target.value)}
$('angle').oninput=e=>{playing=false;let j=J[selected];setTime((+e.target.value-j.limits[0])/(j.limits[1]-j.limits[0]))}
$('timeline').oninput=e=>{playing=false;setTime(+e.target.value)}
$('play').onclick=()=>{if(!playing){if(t>=1&&direction===1)setTime(0);if(t<=0&&direction===-1)setTime(1)}playing=!playing;dirty=true}
$('rate').onchange=e=>fps=+e.target.value
$('reverse').onclick=()=>{direction*=-1;dirty=true}
$('reset').onclick=()=>setMode(mode)
$('front').onclick=()=>preset([1,0,0]);$('side').onclick=()=>preset([0,-1,0]);$('top').onclick=()=>preset([.0001,0,1])
$('home').onclick=()=>preset();$('focus').onclick=()=>preset(undefined,'focus')
$('nav').onclick=e=>{let m=e.target.dataset.mode;if(m)setMode(m,m!=='pose')}
let previous
canvas.addEventListener('pointerdown',e=>{previous=[e.clientX,e.clientY];if(mode==='tour'&&playing){playing=false;dirty=true}})
canvas.addEventListener('pointerup',e=>{
 if(!previous||Math.hypot(e.clientX-previous[0],e.clientY-previous[1])>4||!['pose','explode'].includes(mode))return
 let r=canvas.getBoundingClientRect(),ray=new CAD.Raycaster()
 ray.setFromCamera({x:(e.clientX-r.left)/r.width*2-1,y:1-2*(e.clientY-r.top)/r.height},camera)
 let hit=ray.intersectObjects(meshes,false)[0]
 if(hit){playing=false;pick(hit.object.tag)}
})
controls.addEventListener('change',()=>{if(!playing)renderer.render(scene,camera)})
new ResizeObserver(()=>{dirty=true}).observe(view)
window.addEventListener('keydown',e=>{if(e.code==='Space'&&document.activeElement===document.body){e.preventDefault();$('play').click()}})
function update(now){
 let dt=curr?Math.min(.16,(now-curr)/1000):0;curr=now
 if(playing){
   let n=t+direction*fps*dt/({pose:6,explode:8,work:5,walk:2,tour:36}[mode])
   if(n>=1||n<=0){
     if(['walk','tour'].includes(mode))n=(n+1)%1
     else if(mode==='pose')direction*=-1
     else{playing=false;direction*=-1}
   }
   setTime(n)
 }
 if(dirty)refresh()
 requestAnimationFrame(update)
}
function route(){
 const key=location.hash.slice(1);
 if(key==='files')return;
 const m=Object.hasOwn(modes,key)?key:'pose';
 setMode(m,m!=='pose');
}
if(location.hash==='#files')setMode('pose');else route();
addEventListener('hashchange',route);
$('failure').hidden=true;requestAnimationFrame(update)
