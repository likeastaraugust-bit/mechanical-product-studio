const THREE=CAD, V=CAD.Vector3, M=CAD.Matrix4, J=MODEL.j
const view=document.querySelector('#view'), canvas=document.querySelector('#robot')
let renderer=new CAD.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})
renderer.outputColorSpace=CAD.SRGBColorSpace
const scene=new CAD.Scene(),camera=new CAD.OrthographicCamera(-900,900,800,-800,5,11000)
camera.up.set(0,0,1)
const controls=new CAD.OrbitControls(camera,canvas)
controls.enableDamping=false;controls.minZoom=.18;controls.maxZoom=17;controls.zoomSpeed=.86
const posZ=MODEL.box[0][2], meshes=[], axes=[], aux=[], station=[], leftTools=[],rightTools=[]
let selected=-1, shade=true,phase='pose',t=0,playing=false,fps=1,span=1590,curAngles=Array(28).fill(0),showWork=false
let base=new CAD.HemisphereLight(0xeaf4ff,0x93abc6,1.64)
scene.add(base)
for(let [p,c,k] of [[[550,-720,1250],0xfffbf4,2.35],[[-950,550,850],0xc8e2ff,2.45],[[870,480,-120],0x9bb9e3,.42]]){let l=new CAD.DirectionalLight(c,k);l.position.set(...p);scene.add(l)}
function inflate(s,Ty){return new Ty(CAD.unzlibSync(Uint8Array.from(atob(s),c=>c.charCodeAt(0))).buffer)}
function solid(g,c){const o=new CAD.Mesh(g,new CAD.MeshStandardMaterial({color:c,metalness:.2,roughness:.58,side:CAD.DoubleSide}))
o.matrixAutoUpdate=false;scene.add(o);return o}
for(let p of SURF){
 const g=new CAD.BufferGeometry()
 g.setAttribute('position',new CAD.BufferAttribute(Float32Array.from(inflate(p.v,Int16Array),v=>v/50),3))
 g.setAttribute('normal',new CAD.BufferAttribute(Float32Array.from(inflate(p.n,Int8Array),v=>v/127),3))
 g.setIndex(new CAD.BufferAttribute(inflate(p.f,Uint16Array),1))
 const o=solid(g,p.color);o.tag=p.i;o.c0=p.color
 if(p.i<29)meshes.push(o);else station.push(o)
}
function box(sz,v,col,list,tag){
 let p=[],n=[]
 for(let i=0;i<3;i++)for(let side of [-1,1]){
   const a=(i+1)%3,b=(i+2)%3
   for(let [sa,sb] of [[-1,-1],[1,-1],[1,1],[1,1],[-1,1],[-1,-1]]){
   let pt=[0,0,0],no=[0,0,0];no[i]=side;pt[i]=side*sz[i]/2;pt[a]=sa*side*sz[a]/2;pt[b]=sb*sz[b]/2;p.push(...pt);n.push(...no)
   }
 }
 let g=new CAD.BufferGeometry();g.setAttribute('position',new CAD.BufferAttribute(new Float32Array(p),3));g.setAttribute('normal',new CAD.BufferAttribute(new Float32Array(n),3));let m=solid(g,col);m.local=v;m.tag=tag;list.push(m)
}
function gripper(list,r){
 box([12,36,36],[79,0,0],'#158975',list)
 box([47,37,30],[108,0,0],'#334967',list)
 box([19,56,23],[141,0,0],'#5b748d',list)
 for(let a of [-1,1]){
   box([36,8,13],[165,(r+5)*a,0],'#156e73',list,a)
   box([22,5,10],[192,(r+2.5)*a,0],'#32c5a2',list,a)
   box([5,2,10],[183,(r+5)*a,0],'#156e73',list,a)
 }
}
gripper(leftTools,12);gripper(rightTools,9)
const groundGap=MOT.bench[2]-posZ
box([124,93,26],[0,0,-13],'#8193a7',aux)
box([60,60,groundGap-44],[0,0,-26-(groundGap-44)/2],'#8a9aaa',aux)
box([190,160,18],[0,0,-groundGap+9],'#556f89',aux)
function segments(p,c,opacity){
 const g=new CAD.BufferGeometry(),ar=new CAD.BufferAttribute(new Float32Array(p),3);g.setAttribute('position',ar)
 const l=new CAD.LineSegments(g,new CAD.LineBasicMaterial({color:c,transparent:true,opacity,depthWrite:false}));scene.add(l);l.frustumCulled=false;return l
}
const gridcoords=[]
for(let i=-8;i<=8;i++){gridcoords.push(i*100,-800,posZ,i*100,800,posZ,-800,i*100,posZ,800,i*100,posZ)}
const grid=segments(gridcoords,0x6485a7,.16)
const branches=segments(new Array(28*6).fill(0),0x6286a8,.46)
const axis=segments([-65,0,0,65,0,0],0xdb5340,1)
axis.material.depthTest=false;axis.renderOrder=100
function shadow(w,h,a){
 let ca=document.createElement('canvas');ca.width=ca.height=128;let cx=ca.getContext('2d')
 let d=cx.createRadialGradient(64,64,1,64,64,64);d.addColorStop(0,'rgba(16,34,52,'+a+')');d.addColorStop(.5,'rgba(22,46,66,'+a*.51+')');d.addColorStop(1,'rgba(34,54,74,0)')
 cx.fillStyle=d;cx.fillRect(0,0,128,128)
 let obj=new CAD.Mesh(new CAD.PlaneGeometry(w,h),new CAD.MeshBasicMaterial({map:new CAD.CanvasTexture(ca),transparent:true,depthWrite:false}));scene.add(obj);return obj
}
let shadows=[shadow(425,179,.32),shadow(425,179,.32),shadow(845,665,.16)]
function cameraFit(){
 let width=view.clientWidth,height=view.clientHeight,ar=width/height,H=span*Math.max(1,(phase==='explode'?1.06:.68)/ar)
 camera.left=-H*ar/2;camera.right=H*ar/2;camera.top=H/2;camera.bottom=-H/2;camera.updateProjectionMatrix()
}
function setView(d=[1,-.58,.25],target=[40,0,-108],height=1550){
 controls.target.set(...target);camera.position.set(...target).add(new V(...d).normalize().multiplyScalar(4300))
 camera.zoom=1;span=height;cameraFit();controls.update()
}
function resize(){renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,2));renderer.setSize(view.clientWidth,view.clientHeight,false);cameraFit()}
new ResizeObserver(resize).observe(view)
function trans(a){return new M().makeTranslation(...a)}
function snap(obj,m){obj.matrix.copy(m);obj.matrixWorldNeedsUpdate=true}
function smooth(x){x=Math.min(1,Math.max(0,x));return x*x*(3-2*x)}
function sample(arr,u){let p=Math.min(arr.length-1,Math.max(0,u*(arr.length-1))),i=Math.floor(p),f=p-i;return arr[i].map((x,k)=>x+f*((arr[i+1]||arr[i])[k]-x))}
function delta(i,t){
 const a=smooth(t*3),b=smooth(t*3-1),c=smooth(t*3-2)
 if(i===0)return [0,0,0]
 if(i<=12){
  let s=i<7?1:-1,k=(i-1)%6
  return [0,s*(144*b+24*c*k),-80*b-c*[0,138,237,381,480,572][k]]
 }
 if(i<15)return [0,0,(i===13?79:218)*b]
 let s=i<22?1:-1,k=(i-15)%7
 return [[0,0,0,0,132,255,380][k]*c,s*(407*a+[0,134,172,186,210,230,250][k]*c),195*b-[0,0,132,286,286,286,286][k]*c]
}
function paint(){
 for(let m of meshes){
  let hi=m.tag===selected
  m.material.color.set(hi?'#eb8239':m.c0)
  m.material.emissive.set(hi?'#6a3013':'#000000')
 }
}
let W=[]
function frame(mode,u){
 const st=mode==='work',ex=mode==='explode',q=st?sample(MOT.work,u):mode==='walk'?sample(MOT.walk,u):[...curAngles,0,0,0,0,0]
 let ln=branches.geometry.attributes.position
 W=[trans(q.slice(28,31))]
 for(let j of J.slice(1)){
  let m=W[j.parent].clone().multiply(trans(j.xyz)).multiply(new M().makeRotationAxis(new V(...j.axis),q[j.i-1]))
  if(ex){
    let v=delta(j.i,u),prev=delta(j.parent,u)
    for(let k=0;k<3;k++){ln.array[(j.i-1)*6+k]=m.elements[12+k];m.elements[12+k]+=v[k]-prev[k];ln.array[(j.i-1)*6+k+3]=m.elements[12+k]}
  }
  W.push(m)
 }
 for(let m of meshes)snap(m,W[m.tag])
 if(selected>=1){
   let j=J[selected],a=new V(...j.axis);let v=new V(1,0,0)
   axis.position.setFromMatrixPosition(W[selected]);axis.quaternion.setFromUnitVectors(v,a);axis.quaternion.premultiply(axis.quaternion.clone().setFromRotationMatrix(W[selected]))
 }
 axis.visible=selected>=1&&mode==='pose'
 branches.visible=ex;ln.needsUpdate=true
 for(let ob of [...leftTools,...rightTools,...station,...aux])ob.visible=st
 if(st){
   for(let i=0;i<3;i++)snap(station[i],trans(MOT.bench).multiply(trans([0,0,i===2?q[31]:0])))
   for(let m of aux)snap(m,trans(MOT.bench).multiply(trans(m.local)))
   for(let [k,list] of [[21,leftTools],[28,rightTools]])for(let m of list){
      let v=[...m.local];v[1]+=(k===21?-27.86:27.86)+(m.tag||0)*(k===21?q[32]:0)
      snap(m,W[k].clone().multiply(trans(v)))
   }
 }
 grid.visible=!ex&&shade
 if(mode==='walk')grid.position.x=-(u*180)%100
 else grid.position.x=0
 shadows[0].position.set(W[6].elements[12]+20,W[6].elements[13],posZ+1)
 shadows[1].position.set(W[12].elements[12]+20,W[12].elements[13],posZ+1)
 shadows[2].position.set(-50,0,posZ+.5)
 shadows.forEach((s,i)=>{s.visible=grid.visible;s.material.opacity=i<2?Math.max(.16,1-Math.abs(W[i?12:6].elements[14]-posZ-45)/77):1})
 renderer.render(scene,camera)
 return q
}
resize();setView()
