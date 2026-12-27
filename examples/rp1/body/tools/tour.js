const duration=36
function orbit(a,e){return [Math.cos(a),Math.sin(a),e]}
function tour(sec){
 let a,m,u,h,d,r,step,headline,detail,focus
 if(sec<3){
    const p=smooth(sec/3);m='pose';u=0;step='01';headline='原型与运动链';detail='骨盆为基准。左右臂各 7 轴，左右腿各 6 轴，腰部 2 轴。';focus='29  个连杆'
    d=orbit(-.93+p*.42,.235);h=1495+155*p;r=[38,0,-115]
 }else if(sec<16){
    const x=sec-3;u=x<7?smooth(x/7):1-smooth((x-8)/5);m='explode';step='02'
    headline=x<8?(u<.333?'双臂脱离肩座':u<.667?'躯干与下肢分离':'关节连杆展开'):'按层级复位'
    detail='展开方向用于识别父子关系，未包含紧固件、线缆和拆卸工艺。'
    focus=Math.round(u*100)+' %  展开'
    let b=smooth(u*1.3)
    h=1650+1200*b;r=[38+54*b,0,-115-150*b];d=orbit(-.51+.26*Math.sin(x/13*Math.PI),.235-.105*b)
 }else if(sec<23){
    const x=sec-16;m='walk';u=x/2%1;step='03';headline='双足交替迈步';detail='跟随骨盆观察脚底轨迹。平地逆运动学示意，未求解平衡与驱动力。';focus='2.0 s  步态周期'
    h=1510;r=[12,0,-128];d=orbit(-.48-1.03*smooth(x/7),.14)
 }else{
    const x=sec-23,p=smooth((x-2)/2.75),q=smooth((x-10)/3);m='work';u=smooth((x-4)/5.1);step='04';headline=u<.15?'左侧扶套，右侧对中':u<.85?'沿轴线插入':'轴肩贴合套端面'
    detail='I1 工位示意。夹持器按 125 mm 估算，未验证力控和实机精度。'
    focus='余程  '+sample(MOT.work,u)[31].toFixed(1)+' mm'
    let z=p*(1-q);d=orbit(-.73+.45*z+.35*q,.17+.098*z)
    h=1040*(1-z)+298*z+465*q;r=[80+175*z,0-15*z,106-128*z-205*q]
 }
 return {m,u,step,headline,detail,focus,d,h,r}
}
function movie(sec){
 const s=tour(sec);phase=s.m;setView(s.d,s.r,s.h)
 frame(s.m,s.u);return s
}
