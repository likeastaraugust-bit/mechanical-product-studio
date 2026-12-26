// Single timeline for deterministic export at 30 fps.
const reel=document.createElement('canvas'),fc=reel.getContext('2d',{alpha:false})
reel.width=1920;reel.height=1080
const textAt=(s,x,y,size,c='#e9f5ff',weight=500)=>{
 fc.fillStyle=c;fc.font=weight+' '+size+'px "PingFang SC",system-ui,sans-serif';fc.fillText(s,x,y)
}
function line(x,y,u,v,color,w=2){
 fc.beginPath();fc.moveTo(x,y);fc.lineTo(u,v);fc.strokeStyle=color;fc.lineWidth=w;fc.stroke()
}
const shots=[
 [0,3.8,0,'同轴关节模组','J1   /   ROTARY JOINT','固定外壳 · 运动输出法兰','Ø18 × 19 mm', [0,0,0,82,10,27],[0,0,0,39,19,30]],
 [3.8,8,0,'剖开动力单元','SECTION   /   01','分段移开 · 显示内部','9 槽定子 · 8 极转子',[0,0,0,15,12,34],[0,0,0,38,18,34]],
 [8,12.5,1,'行星减速机构','PLANETARY   /   02','内齿圈固定 · 太阳轮输入','18 / 18 / 54 齿',[2,0,0,66,11,24],[2,0,0,90,0,20]],
 [12.5,17,2,'分解模组','EXPLODED   /   03','从固定端盖到输出法兰','51 个实体 · 分组示意',[0,0,0,35,16,34],[-11,0,0,28,18,78]],
 [17,24.5,4,'装回掌架','INSTALL   /   04','先预装，再插入掌架','耳座与横销定位',[30,27,2,28,16,94],[-1,-8,2,27,16,79]],
 [24.5,30,3,'单轴屈伸','FLEXION   /   05','食指近节与法兰同步','其余关节保持静止',[-6,1,25,71,9,211],[-12,3,8,34,12,230]]
]
window.frameJ1=(t,hero=false)=>{
 movie=true;playing=false;camera.zoom=1;selected=''
 if(canvas.width!==1920||aspect!==1920/1080){renderer.setPixelRatio(1);aspect=1920/1080;renderer.setSize(1920,1080,false)}
 const i=shots.findLastIndex(s=>t>=s[0]),[start,end,k,title,cap,sub,dim,v1,v2]=shots[i]
 const u=clamp((t-start)/(end-start)),s=ease(u),a=hero?[0,0,0,28,16,29]:vec(v1,v2,s)
 const progress=[s,(1-Math.cos(2*Math.PI*u))/2,s,s,clamp((u-.05)/.90),(1-Math.cos(2*Math.PI*u))/2][i]
 const off=(hero?0:.245)*a[5],yaw=a[3]*rad
 a[0]-=Math.cos(yaw)*off;a[2]+=Math.sin(yaw)*off
 draw(k,progress,a,i===0)
 const bg=fc.createRadialGradient(1190,480,5,1190,480,1210)
 bg.addColorStop(0,'#425b70');bg.addColorStop(.65,'#192e40');bg.addColorStop(1,'#0b1c2a')
 fc.fillStyle=bg;fc.fillRect(0,0,1920,1080);fc.drawImage(canvas,0,0)
 if(!hero){
  const left=fc.createLinearGradient(0,0,780,0)
  left.addColorStop(0,'#0b1c2a');left.addColorStop(.58,'#0b1c2aef');left.addColorStop(1,'#0b1c2a00')
  fc.fillStyle=left;fc.fillRect(0,0,780,1080)
  const sea='#86eed8',muted='#b6c9da',copper='#ffc077'
  textAt('J1     /     DH16     ·     MCP',78,89,24,sea,650)
  textAt('DEXTEROUS HAND STUDIO',78,132,21,muted)
  textAt(cap,78,307,24,sea,550)
  textAt(title,76,407,65,'#ecf7ff',650)
  line(78,455,164,455,sea,5);textAt(sub,78,530,31,muted);textAt(dim,78,590,31,muted)
  if(k===4){
   const j=indexOf(5,progress)
   textAt('0'+(j+1)+'  /  05',78,755,41,copper)
   textAt(order[j],78,825,33)
  }else if(k===2){
   textAt(Math.round(progress*100)+' %',78,760,50,copper)
   textAt('轴向分解进度',78,820,28)
  }else{
   const theta=angleAt(k,progress)
   for(const [j,c,f,title] of [[0,copper,4,'输入'],[1,sea,1,'输出']]){
    const y=734+j*105
    textAt(title,78,y,28,muted);textAt((f*theta).toFixed(1)+'°',204,y,39,c)
    line(78,y+28,493,y+28,'#2c475b',5);line(78,y+28,78+415*theta*f/300,y+28,c,5)
   }
  }
  if(i===2){
   const markers=[]
   function dot(id,at,col){
    const uv=projectionOf(id,at),x=uv[0]*1920,y=uv[1]*1080
    fc.fillStyle=col;fc.beginPath();fc.arc(x,y,7,0,Math.PI*2);fc.fill();return [x,y]
   }
   for(let j=0;j<3;j++){
    const b=j*120*rad,c=Math.cos(b),d=Math.sin(b)
    markers.push(dot('PIN'+(j+1),[5.33,c*4.5,d*4.5],sea))
    dot('PL'+(j+1),[3.8,c*6.05,d*6.05],'#14435c')
   }
   dot('SUN',[3.8,1.58,0],'#fff3bb')
   fc.setLineDash([10,7])
   markers.forEach((q,j)=>line(...q,...markers[(j+1)%3],sea,2))
   fc.setLineDash([])
  }
  textAt('原创数字样件    /    运动学示意    ·    未经实测',78,987,23,muted)
  line(78,1028,1842,1028,'#325062',3);line(78,1028,78+t/30*1764,1028,sea,4)
  fc.fillStyle='rgba(9,21,33,'+(.93*(1-Math.min(ease((t-start)/.17),ease((end-t)/.17))))+')';fc.fillRect(0,0,1920,1080)
 }
 return reel.toDataURL('image/jpeg',.96).split(',')[1]
}
