"""J1 interface control drawing. Run python -B src/interface.py under Python 3.12
with ezdxf and reportlab on macOS. Coordinates in the A3 layout are in paper mm.
DXF modelspace uses true mm with the axial view centred at the origin.
"""
from pathlib import Path
import sys,math
import ezdxf
from ezdxf.enums import TextEntityAlignment
sys.path.append(str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/python/lib/python3.12/site-packages'))
from reportlab.pdfgen import canvas
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
ROOT=Path(__file__).resolve().parents[1]
name=ROOT/'J1-interface'
S=5
C=210; H=189; L=72; R=348
def u(x,y):return ((x-C)/S,(y-H)/S)
doc=ezdxf.new('R2018',setup=True,units=ezdxf.units.MM)
ms=doc.modelspace()
doc.styles.new('CN',dxfattribs={'font':'simhei.ttf'})
doc.linetypes.add('J1CTR',[2.2,1.4,-.3,.2,-.3])
doc.linetypes.add('J1HID',[.95,.65,-.30])
ink='#132F42'; fixed='#17648B'; out='#AD4E1E'; gray='#4E6779'
for l,aci,w,lt in [('BODY',7,50,''),('FIX',5,50,''),('OUT',30,50,''),('CTR',4,18,'J1CTR'),('HID',8,20,'J1HID'),('DIM',3,20,''),('NOTE',7,20,''),('EAR',6,35,''),('PCD',4,18,'J1CTR')]:
 doc.layers.add(l,color=aci,lineweight=w,linetype=lt or 'Continuous')
dim={'dimlfac':1.,'dimtxt':.61,'dimexe':.35,'dimexo':.3,'dimgap':.19,'dimasz':.55,
 'dimblk':'','dimtad':1,'dimtxsty':'LiberationSans','dimdec':3,'dimzin':8,'dimdsep':46}
doc.dimstyles.duplicate_entry('EZDXF','J1MM')
doc.dimstyles.get('J1MM').update_dxf_attribs(dim)
for k,t in [('t','Light'),('b','Medium')]:
 pdfmetrics.registerFont(TTFont(k,'/System/Library/Fonts/STHeiti '+t+'.ttc',subfontIndex=1))
pdf=canvas.Canvas(str(name)+'.pdf',pagesize=(420*mm,297*mm))
pdf.setTitle('J1 | 食指掌指关节 · 同轴模组接口图')
pdf.scale(mm,mm)
def pen(c,w=.25,d=None):
 pdf.setStrokeColor(HexColor(c)); pdf.setLineWidth(w); pdf.setDash(d or [])
def box(x,y,a,b,c):
 pdf.setFillColor(HexColor(c));pdf.rect(x,y,a-x,b-y,fill=1,stroke=0)
def line(x,y,a,b,c=gray,w=.23,layer=None,d=None):
 pen(c,w,d);pdf.line(x,y,a,b)
 if layer:ms.add_line(u(x,y),u(a,b),dxfattribs={'layer':layer})
def circle(x,y,r,c,w=.46,layer=None,d=None,f=None):
 pen(c,w,d)
 if f:pdf.setFillColor(HexColor(f))
 pdf.circle(x,y,r,stroke=1,fill=bool(f))
 if layer:ms.add_circle(u(x,y),r/S,dxfattribs={'layer':layer})
def label(x,y,t,size=3.7,c=ink,align='l',bold=False,cad=False,rot=0):
 pdf.saveState();pdf.translate(x,y);pdf.rotate(rot);pdf.setFillColor(HexColor(c))
 pdf.setFont('b' if bold else 't',size)
 {'l':pdf.drawString,'m':pdf.drawCentredString,'r':pdf.drawRightString}[align](0,-.34*size,t)
 pdf.restoreState()
 if cad:
  a={'l':TextEntityAlignment.MIDDLE_LEFT,'m':TextEntityAlignment.MIDDLE_CENTER,'r':TextEntityAlignment.MIDDLE_RIGHT}[align]
  ms.add_text(t,height=.80*size/S,dxfattribs={'style':'CN','layer':'NOTE','rotation':rot}).set_placement(u(x,y),align=a)
def arrow(x,y,dx,dy,c=gray,n=3):
 p=pdf.beginPath();p.moveTo(x,y)
 for v in (1,-1):p.lineTo(x-n*dx+v*.15*n*dy,y-n*dy-v*.15*n*dx)
 p.close();pdf.setFillColor(HexColor(c));pdf.drawPath(p,stroke=0,fill=1)
def dimh(x,a,y,b,base,show=None,cad=True):
 for i,j in [(x,y),(a,b)]:
  sign=1 if base>j else -1;line(i,j+sign*1.2,i,base+sign*1.65)
 line(x,base,a,base);arrow(x,base,-1,0);arrow(a,base,1,0)
 label((x+a)/2,base+3,show or '%g'%((a-x)/S),4,ink,'m')
 if cad:ms.add_linear_dim(u(x,base),u(x,y),u(a,b),dimstyle='J1MM',dxfattribs={'layer':'DIM'}).render()
def dimv(x,y,b,base,txt='Ø<>'):
 for j in (y,b):line(x-1.1,j,base-1.65,j)
 line(base,y,base,b);arrow(base,y,0,-1);arrow(base,b,0,1)
 label(base-3,(y+b)/2,txt.replace('<>','%g'%((b-y)/S)),4,ink,'m',rot=90)
 ms.add_linear_dim(u(base,y),u(x,y),u(x,b),angle=90,text=txt.replace('Ø','%%c'),dimstyle='J1MM',dxfattribs={'layer':'DIM'}).render()
ctr=[7,1.5,1,1.5]
def face(x,sg):
 c=out if sg==1 else fixed
 layer='OUT' if sg==1 else 'FIX'
 if sg==1:
  circle(x,H,45,gray,.4,'BODY')
  circle(x,H,38.7,gray,.24,'BODY')
 r=45 if sg==-1 else 37.5
 circle(x,H,r,c,.58,layer,f=('#FDF6F0' if sg==1 else '#F0F7FA'))
 if sg==1:
  for beta in (60,180,300):
   t0=math.radians(beta)
   circle(x+22.75*math.cos(t0),H+22.75*math.sin(t0),6,gray,.25,'BODY',f='#F0ECE9')
  circle(x,H,12.15,gray,.25,'BODY',f='#F0ECE9')
 circle(x,H,30,gray,.22,'PCD',ctr)
 line(x-49,H,x+49,H,gray,.19,'CTR',ctr)
 line(x,H-49,x,H+49,gray,.19,'CTR',ctr)
 arrow(x+sg*49,H,sg,0);arrow(x,H+49,0,1)
 label(x+sg*54,H,'+Y',3.5,gray,'m',cad=True)
 label(x+5,H+48,'+Z',3.5,gray,'l',cad=True)
 for i,a in enumerate([0,120,240]):
  t=math.radians(a);p=x+sg*30*math.cos(t);q=H+30*math.sin(t)
  circle(p,q,3.5,c,.51,layer,f='#FFFFFF')
  line(p-5,q,p+5,q,gray,.19,'CTR')
  line(p,q-5,p,q+5,gray,.19,'CTR')
  label(p+(-sg*7.5 if not i else sg*7.5),q+(7 if i!=2 else -7),('U' if sg==1 else 'K')+str(i+1),3.55,c,'m',True,True)
 # Leader to the pitch circle on the quadrant away from the other two bores.
 p=x+sg*30*.6;q=H-30*.8
 a=x+sg*42;b=H-56
 line(p,q,a,b,gray,.23,'DIM');arrow(p,q,-sg*.6,.8)
 line(a,b,a+sg*14,b,gray,.23,'DIM')
 label(a+sg*7,b+3,'PCD 12',3.6,ink,'m',cad=True)
 # A true diameter entity is retained in the DXF for the hole pattern.
 ms.add_diameter_dim(u(x,H),radius=6,angle=53.13 if sg<0 else 126.87,dimstyle='J1MM',override={'dimcen':0},dxfattribs={'layer':'DIM'}).render()
 # Dimension the mating face with a leader outward, above the pitch-circle leader.
 p=x+sg*r*.8;q=H+r*.6
 a=x+sg*47;b=H+35.25
 line(p,q,a,b,c,.23);arrow(p,q,-sg*.8,-.6,c)
 line(a,b,a+sg*11,b,c,.23)
 label(a+sg*5.5,b+3,('Ø18' if sg<0 else 'Ø15'),4.15,c,'m',True)
 ms.add_diameter_dim(u(x,H),radius=r/S,angle=143.13 if sg<0 else 36.87,location=u(a+sg*5.5,b+3),dimstyle='J1MM',override={'dimcen':0},dxfattribs={'layer':'DIM'}).render()
 label(x,129,('CAP   固定端盖' if sg<0 else 'FLANGE   输出法兰   /   浅灰凹槽无安装功能'),3.45,c,'m',True,True)
 label(x,120,'3 × Ø1.4   深 1.2    /    120° 均布',4.05,ink,'m',cad=True)
def frame():
 pen(ink,.48);pdf.rect(9,9,402,279)
 for y in [263,111,30]:line(9,y,411,y,ink,.36)
 box(9,263,13,288,fixed)
 label(19,276,'食指掌指关节   /   同轴旋转模组接口',7.1,ink,'l',True,True)
 label(401,279,'J1-IF-01     /     DH16',5.2,ink,'r',True,True)
 label(401,270,'设计评审用    ·    未放行加工',3.95,out,'r',True,True)
 for x,t,c in [(L,'A    固定端    /    自 −X 看向 +X',fixed),(C,'B    轴向包络    /    自 −Y 看向 +Y',ink),(R,'C    输出端    /    自 +X 看向 −X',out)]:
  label(x,253,t,4.3,c,'m',True,True)
 for x in (137,282):line(x,37,x,104,'#A4B6C0')
 for x in [105,190,270,331]:line(x,9,x,30,gray)
 for x,t,b in [(16,'图样性质','原创改装  /  接口设计'),(112,'投影约定','第三角法  ·  初始位 0°'),(197,'图幅  /  主视图比例','A3     /     5 : 1'),(277,'长度单位','mm'),(338,'版次  /  图页','R0     /     1  of  1')]:
  label(x,24,t,3.2,gray);label(x,15.8,b,4.35,ink,'l',True)
def axial():
 x=162.5;a=257.5
 # Shell ends at X=9.12, flange at X=9.50.
 shell=255.6
 box(x,144,shell,234,'#F6F9FA')
 box(shell,151.5,a,226.5,'#F6F9FA')
 for z,v in [(144,1),(234,-1)]:
  line(shell,z,shell,z+6.3*v,ink,.4,'BODY')
  line(C+38.25,z+6.3*v,shell,z+6.3*v,ink,.32,'BODY')
  line(C+38.25,z+7.5*v,a,z+7.5*v,out,.38,'OUT')
  line(C+38.25,z+6.3*v,C+38.25,z+7.5*v,ink,.35,'BODY')
 line(x+7.75,144,x+7.75,234,gray,.24,'BODY')
 label(C+4,167,'壳体退距 0.38',3.5,gray,cad=True)
 for j in (144,234):line(x,j,shell,j,ink,.42,'BODY')
 for i,v,c,l in [(x,-1,fixed,'FIX'),(a,1,out,'OUT')]:
  edge=i+v*12.5
  box(min(i,edge),149,max(i,edge),229,'#EDF3F6')
  for j in (149,229):line(i,j,edge,j,gray,.35,'EAR')
  line(edge,149,edge,229,gray,.35,'EAR')
  if v==1:
   line(i,149,i,151.5,gray,.35,'EAR')
   line(i,226.5,i,229,gray,.35,'EAR')

  r=45 if v==-1 else 37.5
  line(i,H-r,i,H+r,c,.8,l)
  for t in [-1,0,1]:
   q=H+t*15*math.sqrt(3)
   for j in [q-4,q+4]:line(i,j,edge,j,gray,.2,'HID',[2,1])
   for j in [q-3.5,q+3.5]:line(i,j,i-6*v,j,c,.22,'HID',[1.6,1])
   line(i-6*v,q-3.5,i-6*v,q+3.5,c,.22,'HID',[1.6,1])
  dimh(min(i,edge),max(i,edge),149,149,133)
  label(i+v*6.25,198,'耳',3.6,gray,'m',cad=True)
  label(i-19*v,221,'X = '+('−' if v<0 else '+')+'9.5',3.85,c,'m',True,True)
 line(144,H,276,H,gray,.2,'CTR',ctr);arrow(276,H,1,0)
 line(C,139,C,238,gray,.2,'CTR',ctr);arrow(C,238,0,1)
 label(276,H+4,'+X',3.5,gray,'m',cad=True);label(C+6,238,'+Z',3.5,gray,'m',cad=True)
 label(214,H+5,'O',3.6,ink,'m',cad=True)
 label(C-21,176,'模组包络',3.8,gray,'m',cad=True)
 dimh(x,a,144,144,133);dimh(150,270,149,149,119,'(24)')
 dimv(x,144,234,137)
def notes():
 label(16,102,'01    两端孔心坐标   /   零位',4.65,ink,'l',True,True)
 box(16,84,129,94,'#E8F0F5')
 for j,row in enumerate([['对应锁件','角度','Y','Z'],['K1  /  U1','0°','+6','0'],['K2  /  U2','120°','−3','+5.196'],['K3  /  U3','240°','−3','−5.196']]):
  for x,t in zip([33,66,90,115],row):label(x,89-j*10,t,3.75,ink,'m',j==0,True)
  line(16,84-j*10,129,84-j*10,'#B6C6D1')
 label(16,47,'角度由 +Y 转向 +Z，孔心半径 6。',3.63,gray,cad=True)
 label(16,38.5,'Z 非零值取近似值，理论值为 ±3√3。',3.63,gray,cad=True)
 label(290,102,'03    装配与核验',4.65,ink,'l',True,True)
 for j,t in enumerate(['掌架轴心 (33, 86, 0)，近节轴距 39。','FIXEAR 固定，IF3 随输出端绕 +X 转动。','演示角度 0° 至 75°，机械限位待定。','太阳轮 18 齿，3 个行星轮各 18 齿。','内齿圈 54 齿固定，模数 0.25。','行星架输出，名义减速比 4 : 1。','用影像仪核对孔位，用深度规核对孔深。','材料、公差、锁紧方式与额定力矩待定。']):
  label(290,91-j*7.55,t,3.64,ink if j<6 else out,cad=True)
def detail():
 label(145,102,'02    固定端锁件局部剖面    /    15 : 1',4.65,ink,'l',True)
 x=212;a=x-37.5;b=x+18
 for j in (-1,1):
  for p,q,r,c in [(a,x,12,'#DAE7ED'),(x,b,10.5,'#AFD3E4')]:
   v=70+j*r;t=70+j*17
   box(p,min(v,t),q,max(v,t),c)
   line(p,v,q,v,ink,.36);line(p,v,p,t,ink,.37)
 box(x+15.75,59.5,b,80.5,'#FFFFFF')
 box(b,53,b+5.25,87,'#AFD3E4')
 line(b+5.25,53,b+5.25,87,ink,.33)
 line(b,59.5,b,80.5,ink,.36)
 box(a-10.5,51.25,a,88.75,'#F5DAC6')
 box(a,59.875,x+15.75,80.125,'#F5DAC6')
 for j in (-1,1):
  line(a-10.5,70+j*18.75,a,70+j*18.75,out,.32)
  line(a,70+j*18.75,a,70+j*10.125,out,.32)
  line(a,70+j*10.125,x+15.75,70+j*10.125,out,.32)
 line(a-10.5,51.25,a-10.5,88.75,out,.32)
 line(x+15.75,59.875,x+15.75,80.125,out,.32)
 line(158,70,240,70,gray,.18,d=ctr)
 label(193,75,'Ø1.35',3.65,out,'m',True)
 label(193,64.5,'简化杆部',3.3,out,'m')
 dimh(x,b,87,80.5,92,'1.2',False)
 dimh(x,x+15.75,53,59.875,47,'1.05',False)
 label(246,82,'耳板过孔',3.5,gray)
 label(246,74,'Ø1.6',4,ink,bold=True)
 label(246,61,'孔底余量',3.5,gray);label(246,53,'0.15',4,ink,bold=True)
 label(145,38.5,'K1 至 K3 沿 +X 插入，U1 至 U3 沿 −X 插入。锁头简化。',3.55,gray)
frame();face(L,-1);face(R,1);axial();notes();detail()

for n,t in enumerate(['02   连接名义尺寸','两端各 3 × Ø1.6 耳板过孔。','简化锁件 Ø1.35，伸入 1.05，孔底余量 0.15。','K1 至 K3 沿 +X，U1 至 U3 沿 −X 装入。','端视图只示接口，轴向图只示安装包络。','J1-IF-01   /   R0   /   mm   /   1:1']):
 ms.add_text(t,height=.62,dxfattribs={'style':'CN','layer':'NOTE'}).set_placement(u(145,101-11*n))
pdf.showPage();pdf.save()
doc.set_modelspace_vport(height=66,center=(0,-8))
doc.saveas(str(name)+'.dxf')
def check():
 loaded=ezdxf.readfile(str(name)+'.dxf')
 audit=loaded.audit()
 assert not audit.errors and not audit.fixes
 model=loaded.modelspace()
 dims=[round(d.get_measurement(),7) for d in model.query('DIMENSION')]
 assert sorted(dims)==[2.5,2.5,12,12,15,18,18,19,24],dims
 assert loaded.units==4
 for side,key in ((-1,'FIX'),(1,'OUT')):
  holes=[c for c in model.query('CIRCLE') if c.dxf.layer==key and abs(c.dxf.radius-.7)<1e-7]
  points=sorted((round(side*(c.dxf.center.x-side*27.6),4),round(c.dxf.center.y,4)) for c in holes)
  assert points==[(-3.,-5.1962),(-3.,5.1962),(6.,0.)],points
 print('DXF readback passed:',dims)
check()
