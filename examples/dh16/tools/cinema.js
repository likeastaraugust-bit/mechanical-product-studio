// Deterministic standalone film, no screen capture or playback controls.
const movie=document.createElement('canvas'),fc=movie.getContext('2d',{alpha:false})
const fw=1920,fh=1080,white='#eff6fa',aqua='#71efdc',grey='#a5bdcf',amber='#ffc083'
movie.width=fw;movie.height=fh
function txt(x,y,text,n,color=white,bold=500,mono=false){
 fc.fillStyle=color;fc.font=bold+' '+n+'px '+(mono?'Menlo,Consolas,monospace':'"PingFang SC",system-ui,sans-serif');fc.fillText(text,x,y)
}
function rule(x,y,x2,y2,c,w=2){
 fc.strokeStyle=c;fc.lineWidth=w;fc.beginPath();fc.moveTo(x,y);fc.lineTo(x2,y2);fc.stroke()
}
const cuts=[
 [0,3.5,'open','六路驱动灵巧手','DH16  /  RIGHT HAND',['16 个转动副 · 6 个驱动通道','四指各一路，拇指两路'],[30,91,7,125,9,234],[26,86,1,169,18,235]],
 [3.5,9,'drive','拆开手背驱动舱','DORSAL CASSETTE',['锁紧件 → 压盖 → 驱动模块','已断开电气和绳索连接'],[3,47,-31,151,17,155],[2,48,-37,115,14,170]],
 [9,12.5,'wire','从电机到卷线轮','06  /  BLDC',['银色电机与深色减速器','卷线轮由两端独立支承'],[1,39,-22,152,19,116],[2,40,-20,204,14,118]],
 [12.5,16.5,'wire','收线与回位','TENDON ROUTING',['青色屈曲 · 紫色对掌','橙色为弹性回位示意'],[20,86,1,161,15,233],[18,69,12,96,11,214]],
 [16.5,22.5,'pins','食指的三次对孔','PIN INSERTION',['沿指向送入舌片','再沿关节轴插销'],[42,153,0,37,10,197],[43,135,0,21,12,133]],
 [22.5,26.5,'macro','对指间隙','FINGERTIP GAP',['沿对掌与屈曲两路合拢','末端保留名义间隙'],[39,93,40,39,16,218],[38,87.5,69,83,8,54]],
 [26.5,30,'pen','接近笔杆','PEN  /  Ø 9 mm',['食指与拇指朝同一轴线靠近','计算圆柱包络的最近距离'],[12,87,38,14,13,214],[19,82,48,54,11,199]],
 [30,34,'cup','环抱空杯','CUP  /  Ø 52 mm',['五指以不同幅度收线','仅验证接近，未实测夹持'],[0,86,29,-28,15,221],[-2,71,30,-62,18,203]]
]
function filmFrame(t,poster=false){
 film=true;playing=false;hidden=false;selected=-1;highlight='';camera.zoom=1
 if(canvas.width!==fw||canvas.height!==fh||aspect!==fw/fh){
  renderer.setPixelRatio(1);renderer.setSize(fw,fh,false);aspect=fw/fh
 }
 const i=Math.max(0,cuts.findLastIndex(c=>t>=c[0])),[start,end,k,title,caption,copy,v1,v2]=cuts[i],u=clamp((t-start)/(end-start))
 let v=vec(v1,v2,ease(u)),f=clamp(u*1.15-.04)
 if(i===2)f=.12+.47*u
 if(i===3)f=u<.62?.59+.41*ease(u/.62):1-ease((u-.62)/.38)
 if(i===4)f=clamp(u*1.08-.04)
 if(i===5){f=clamp(u*1.43-.025);v=vec(v1,v2,ease((u-.19)/.68))}
 if(poster){v=[14,79,-23,132,16,255];f=.54}
 const a=v[3]*rad,dx=v[5]*(poster?.0:.243)
 v[0]-=dx*Math.cos(a);v[2]+=dx*Math.sin(a)
 const mm=render(k,f,null,v)
 const gradient=fc.createRadialGradient(1190,460,0,1190,460,1120)
 gradient.addColorStop(0,'#394f62');gradient.addColorStop(.6,'#182939');gradient.addColorStop(1,'#0b1621')
 fc.fillStyle=gradient;fc.fillRect(0,0,fw,fh)
 fc.drawImage(canvas,0,0,fw,fh)
 if(!poster){
  if(i===5&&f>=1){
   const u=new V(37.8473,87.4657,68.6138).project(camera)
   const px=(1+u.x)*fw/2,py=(1-u.y)*fh/2
   rule(px-16,py-5,px-120,py-103,amber,2);rule(px-120,py-103,px-320,py-103,amber,2)
   txt(px-320,py-126,'1.089 mm',33,amber,600,true)
   fc.beginPath();fc.arc(px,py,16,0,Math.PI*2);fc.strokeStyle=amber;fc.stroke()
  }
  const fade=fc.createLinearGradient(0,0,745,0);fade.addColorStop(0,'#0b1621');fade.addColorStop(.66,'#0b1621ef');fade.addColorStop(1,'#0b162100')
  fc.fillStyle=fade;fc.fillRect(0,0,745,fh)
  txt(83,89,'DH16     /     R2',24,aqua,600,true);txt(83,131,'DEXTEROUS HAND STUDIO',21,grey,500,true)
  const shift=18*(1-ease(u*6))
  txt(80,333+shift,'0'+(i+1)+'    /    '+caption,23,aqua,500,true)
  txt(77,423+shift,title,60,white,650);rule(82,462,154,462,aqua,4)
  copy.forEach((s,j)=>txt(82,534+50*j,s,30,grey))
  if(i===2||i===3){
   for(let j=0;j<6;j++){
    const y=663+44*j
    txt(83,y,'0'+(j+1)+'   '+namesCh[j],21,white);rule(240,y-7,453,y-7,'#304756',7)
    rule(240,y-7,240+mm[j]/16*213,y-7,aqua,7);txt(478,y,mm[j].toFixed(1)+' mm',21,aqua,500,true)
   }
  }else{
   const spec=[['Ø10  ×  51 mm','候选动力单元包络'],['0'+Math.min(4,1+Math.floor(f*4))+'   /   04',steps.drive[Math.min(3,Math.floor(4*f))]],[],[],
    ['0'+Math.min(6,1+Math.floor(f*6))+'   /   06',steps.pins[Math.min(5,Math.floor(6*f))]],['1.089 mm','终点 · 两末节最近距离'],['0.402 mm','终点 · 食指至笔杆'],['≈ 0.60 mm','终点 · 五指至杯壁']][i]
   txt(80,769,spec[0],43,amber,600,true);txt(82,826,spec[1],25,white)
  }
  txt(82,998,'数字样件    /    标称几何检查    ·    未经实物验证',22,grey)
  rule(82,1030,1838,1030,'#334a5d',3);rule(82,1030,82+1756*t/34,1030,aqua,4)
  for(const c of cuts)rule(82+1756*c[0]/34,1027,82+1756*c[0]/34,1033,'#0b1621',5)
  const dim=1-Math.min(ease((t-start)/.19),ease((end-t)/.19))
  fc.fillStyle='rgba(10,20,30,'+dim*.94+')';fc.fillRect(0,0,fw,fh)
 }
 return movie.toDataURL('image/jpeg',.96).split(',')[1]
}
window.filmFrame=filmFrame
