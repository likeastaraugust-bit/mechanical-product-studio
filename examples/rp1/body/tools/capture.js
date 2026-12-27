const final=document.createElement('canvas')
final.width=1600;final.height=900;const cx=final.getContext('2d',{alpha:false})
function printLabel(s,x,y,px,c='#183250',bold=500){cx.fillStyle=c;cx.font=bold+' '+px+'px "PingFang SC","Hiragino Sans GB","Arial"';cx.fillText(s,x,y)}
function buildFrame(sec){
 const s=movie(sec),work=s.m==='work',sub=s.m==='explode'
 let bg=cx.createLinearGradient(0,0,0,900);bg.addColorStop(0,'#f7fbff');bg.addColorStop(1,'#dbe6ee');cx.fillStyle=bg;cx.fillRect(0,0,1600,900)
 cx.drawImage(canvas,398,0)
 cx.fillStyle='#102842';cx.fillRect(0,0,398,900)
 cx.fillStyle='#23435a';cx.fillRect(45,120,306,1);cx.fillRect(45,718,306,1)
 printLabel('RP1',43,79,46,'#f4f8fc',800);printLabel('28  DOF',155,76,19,'#81b2fa',700)
 printLabel('整机运动与拆装  /  示意',44,166,22,'#a3b9cd',500)
 printLabel(s.step,39,300,95,'#6fa2f5',700);printLabel('/ 04',171,292,26,'#98b6d4',600)
 printLabel(s.headline,44,365,30,'#f6fbff',700)
 let line='',y=423
 for(let c of s.detail){cx.font='500 20px "PingFang SC","Hiragino Sans GB"';if(cx.measureText(line+c).width>298){printLabel(line,45,y,20,'#c4d5e4');line='';y+=34}line+=c}
 printLabel(line,45,y,20,'#c4d5e4')
 printLabel(s.focus,44,592,25,'#81d7cf',600)
 printLabel('运动学示意  /  未经实机验证',45,775,19,'#e4eff9',500)
 printLabel('RoboParty   ·   93cf6cd   /   I1',45,818,17,'#9eb2c7')
 cx.fillStyle='#365369';cx.fillRect(45,856,306,5);cx.fillStyle='#7cddd8';cx.fillRect(45,856,306*sec/duration,5)
 return final.toDataURL('image/jpeg',.96).split(',')[1]
}
