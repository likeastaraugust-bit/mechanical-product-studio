"""Rebuild the A3 drive review and 1:1 R2018 DXF from the cassette and pose inputs.

Run after poses.py and drive_check.py. Dependencies are the project's Python
environment plus ezdxf, playwright, pypdf and a Chromium / Chrome installation.
No network or OEM CAD download is needed.
"""
from html import escape
from math import pi, radians, degrees, sqrt
from pathlib import Path
import json
import ezdxf
from ezdxf.enums import TextEntityAlignment
from pypdf import PdfReader
from playwright.sync_api import sync_playwright
from drives import ROWS, SIDES, Z, NAMES, COVER_BOLTS, MOUNTS, SPOOL_X, SPOOL_RADIUS
from poses import ARM

OUT = Path(__file__).resolve().parents[1] / 'v2'
JOINTS = ('L1–3', 'R1–3', 'M1–3', 'I1–3', 'T1', 'T2–4')
RPM, TORQUE, R = 85.93, 191.1, SPOOL_RADIUS
SPEED = 2*pi*R*RPM/60
# Local coordinate u increases toward the spool. Only the overall Ø10 × 51 is a catalog envelope.
SEG = [('ENC', -27,-22.9,10),('BLDC',-22.9,5,10),('GEAR',5,24,10),
       ('SPINDLE',24,24.35,2),('SPINDLE',24.35,24.95,4.8),('SPINDLE',24.95,39.15,3),
       ('BUSH',25.2,28.2,7),('BUSH',35.8,38.8,7),('SPOOL',29,35,8),
       ('SPOOL',29,29.7,10.2),('SPOOL',34.3,35,10.2),('LEAD',-31.6,-27,5)]
assert (SPOOL_X, R, ARM, Z)==(32,4,4.5,-17.5)
assert ROWS==(66.25,54.75,43.25,31.75,20.25,8.75) and SIDES==(-1,-1,-1,1,1,1)


def travel():
    poses=json.loads((OUT/'poses.json').read_text(encoding='utf-8'))
    def reduce_pose(name):
        a=poses[name]['angles']
        return [sum(q) for q in a[:4]]+[a[4][0],sum(a[4][1:])]
    for a,b in zip(reduce_pose('open'),reduce_pose('curl')):
        length=ARM*radians(b-a)
        yield b-a,length,degrees(length/R),length/SPEED


def cad():
    doc=ezdxf.new('R2018',setup=True,units=ezdxf.units.MM)
    m=doc.modelspace()
    for name,color in dict(CASE=7,ENC=4,BLDC=152,GEAR=5,SPINDLE=8,BUSH=32,SPOOL=30,
                           LEAD=3,CLAMP=6,AXIS=8,PORT=1,DIM=7,NOTES=7).items():
        doc.layers.add(name,color=color,linetype='CENTER' if name=='AXIS' else 'CONTINUOUS')
    def rect(x,y,w,h,layer,r=0):
        x0,x1=x-w/2,x+w/2
        y0,y1=y-h/2,y+h/2
        b=sqrt(2)-1
        p=[(x0+r,y0,0),(x1-r,y0,b),(x1,y0+r,0),(x1,y1-r,b),
           (x1-r,y1,0),(x0+r,y1,b),(x0,y1-r,0),(x0,y0+r,b)] if r else [
           (x0,y0,0),(x1,y0,0),(x1,y1,0),(x0,y1,0)]
        m.add_lwpolyline(p,format='xyb',close=True,dxfattribs={'layer':layer})
    def circle(x,y,d,layer):
        m.add_circle((x,y),d/2,dxfattribs={'layer':layer})
    def note(x,y,s,h=1.55):
        m.add_text(s,height=h,dxfattribs={'layer':'NOTES'}).set_placement((x,y),align=TextEntityAlignment.MIDDLE_CENTER)
    def axis(x,y,u,v):
        m.add_line((x,y),(u,v),dxfattribs={'layer':'AXIS','ltscale':.15})
    def dim(a,b,base,ang=0):
        m.add_linear_dim(base=base,p1=a,p2=b,angle=ang,dimstyle='EZDXF',
            override={'dimtxt':1.52,'dimasz':1.1,'dimgap':.50,'dimdec':2,'dimlfac':1,'dimexo':.65},
            dxfattribs={'layer':'DIM'}).render()
    rect(0,37.5,86,72,'CASE',3)
    rect(0,37.5,83,69,'CASE',2)
    for x,y in COVER_BOLTS:
        for d in (1.98,3.4):circle(x,y,d,'CASE')
    for x,y in MOUNTS:
        rect(x,y,22,6,'CLAMP',1.6)
        circle(x,y,3.36,'CLAMP')
    for i,(y,s) in enumerate(zip(ROWS,SIDES)):
        axis(-45,y,45,y)
        for layer,a,b,d in SEG:rect(s*(a+b)/2,y,b-a,d,layer)
        rect(s*SPOOL_X,y+4,3.5,2.3,'PORT',1.05)
        note(50,y,'V%d  '%(i+1)+JOINTS[i].replace('–','-'))
    for s,y in [(1,ROWS[4]),(-1,ROWS[1])]:rect(-s*35.3,y,7.4,32,'LEAD',.95)
    dim((-43,73.5),(43,73.5),(0,81))
    dim((-43,1.5),(-43,73.5),(-57,30),90)
    dim((-40,ROWS[5]),(-40,ROWS[4]),(-49,14),90)
    dim((-24,31.75),(24,31.75),(0,-7))
    dim((24,31.75),(24,50),(60,38),90)
    note(0,90,'01   /   CASSETTE   +Z    |    P00 XY    |    Z AXES -17.5',2.2)
    note(0,-14,'CLAMP overlay on palm side   /   PORT = tendon exits only   /   +Y to fingers')
    u,y=107,62
    for layer,a,b,d in SEG:
        if layer=='LEAD':d=.5
        rect(u+(a+b)/2,y,b-a,d,layer)
    axis(u-33,y,u+42,y)
    axis(u+32,y-11,u+32,y+10)
    dim((u-27,y+5),(u+24,y+5),(u,81))
    dim((u+29,y+5.1),(u+35,y+5.1),(u,75))
    dim((u-27,y-5),(u-27,y+5),(u-37,y),90)
    dim((u+26.7,y-3.5),(u+37.3,y-3.5),(u+32,49))
    note(111,90,'02   /   ENVELOPE   V4   |   U = +X    |   Z UP',2.2)
    note(110,42,'BUSH 2x OD7 / ID3.02 x 3   |   JOURNAL D3   |   BARREL D8   |   FLANGE D10.2')
    note(110,36,'CATALOG D10 x 51 ONLY. VERIFY SHAFT, RETENTION, TOLERANCES AND LEADS.')
    for r,s in enumerate(('DH16-R2    /    DORSAL DRIVE     +     6 CHANNELS',
         'ECP10030H12-S002  +  FS10-1024  +  PG10C-0256',
         'MODEL SPACE  1:1   /   mm    |    OUTLINES ONLY',
         'INTERFACE STUDY   /   NOT FOR FABRICATION')):
        note(110,23-r*9,s,2 if r in (0,3) else 1.7)
    rect(110,9.5,87,38,'CASE')
    doc.set_modelspace_vport(125,center=(47,37))
    path=OUT/'interfaces.dxf'
    doc.saveas(path)
    loaded=ezdxf.readfile(path)
    audit=loaded.audit()
    assert not audit.errors and not audit.fixes
    assert len(loaded.modelspace().query('DIMENSION'))==9


INK='#132f40'
BLUE='#326177'
GREY='#4c6676'
PALE='#eef4f6'
TEAL='#007b72'
RUST='#ac4815'
RULE='#c3d1d7'
WHITE='#ffffff'
PEACH='#feeee1'
COLOR=dict(ENC='#16665e',BLDC='#b0c9d5',GEAR='#436a84',SPINDLE='#94a7b4',BUSH='#dab676',SPOOL='#ee8134',LEAD='#e0ba67')
svg=[]
add=svg.append


def box(x,y,w,h,c=PALE,r=0,stroke='none',sw=1):
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{stroke}" stroke-width="{sw}"/>')


def line(x,y,u,v,c=RULE,w=1,dash='none'):
    add(f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="{c}" stroke-width="{w}" stroke-dasharray="{dash}"/>')


def circle(x,y,r,c,stroke='none',w=1):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{stroke}" stroke-width="{w}"/>')


def txt(x,y,s,size=18,c=INK,b=400,a='start',rot=0):
    add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{c}" font-weight="{b}" text-anchor="{a}" transform="rotate({rot} {x} {y})">{escape(str(s))}</text>')


def horizontal(a,b,y,s):
    line(a,y,b,y,GREY,1.25)
    for x in (a,b):line(x-4,y+5,x+4,y-5,GREY,1.75)
    txt((a+b)/2,y-7,s,17,BLUE,600,'middle')


def heading(x,y,n,s):
    box(x,y-18,32,25,TEAL,3)
    txt(x+16,y+1,n,16,WHITE,700,'middle')
    txt(x+46,y+2,s,22,INK,650)


def page(n,title,en):
    add('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1680 1188">')
    box(0,0,1680,1188,WHITE)
    box(60,53,9,77,TEAL)
    txt(91,71,'DEXTEROUS HAND STUDIO     /     DH16-R2     +     '+en,17,TEAL,700)
    txt(89,127,title,42,INK,700)
    txt(1620,81,'手背驱动舱   /   方案评审',23,BLUE,650,'end')
    txt(1620,121,'单位 mm     ·     A3     ·     示意图请勿量取尺寸',17,GREY,500,'end')
    line(60,153,1620,153,INK,2)
    line(60,1100,1620,1100,INK,1.8)
    txt(60,1140,'DH16   /   DRIVE   ·   R2',18,INK,700)
    txt(406,1140,'几何与性能估算，仅供方案比较。输出轴接口、走线、载荷与温升须经实物验证。',17,RUST,550)
    txt(1620,1140,f'0{n}   /   03',20,INK,700,'end')


def table(x,y,width,headers,rows,col,step=44):
    box(x,y,width,41,INK)
    for h,dx in zip(headers,col):txt(x+dx,y+27,h,16,WHITE,550)
    for i,row in enumerate(rows):
        ry=y+41+i*step
        if i%2==0:box(x,ry,width,step,PALE)
        for k,(s,dx) in enumerate(zip(row,col)):
            txt(x+dx,ry+step/2+6,s,17,TEAL if not k else INK,650 if not k else 450)
    line(x,ry+step,x+width,ry+step)


def plan():
    page(1,'六路无刷驱动如何放进手背','PACKAGING')
    heading(60,202,'A','驱动舱平面投影  /  从掌侧沿 −Z 观察，隐藏掌架与压盖')
    k=8.8
    X=lambda x:515+k*x
    Y=lambda y:625-k*(y-37.5)
    def part(x,y,w,h,c,r=0,stroke=INK):
        box(X(x-w/2),Y(y+h/2),w*k,h*k,c,r*k,stroke,1.5)
    for x in (-43,43):line(X(x),Y(73.5),X(x),252,GREY)
    horizontal(X(-43),X(43),265,'86')
    for y in (1.5,73.5):line(X(-43),Y(y),79,Y(y),GREY)
    line(90,Y(1.5),90,Y(73.5),GREY)
    txt(79,625,'72',17,BLUE,650,'middle',-90)
    part(0,37.5,86,72,'#dbe6ea',3)
    part(0,37.5,83,69,'#f7f9fa',2)
    for x,y in COVER_BOLTS:
        circle(X(x),Y(y),14,WHITE,BLUE,1.5)
        circle(X(x),Y(y),7,BLUE)
    for s,y in [(1,ROWS[4]),(-1,ROWS[1])]:
        part(-s*35.3,y,7.4,32,'#238376',.95)
        for d in (-11.5,0,11.5):
            for j in range(4):circle(X(-s*35.3),Y(y+d+j*1.2-1.8),2.6,'#f8e8b1')
    for idx,(s,y) in enumerate(zip(SIDES,ROWS)):
        for layer,a,b,d in SEG:part(s*(a+b)/2,y,b-a,d,COLOR[layer])
        for u in (7.4,11,14.6,18.2,21.8):
            line(X(s*u),Y(y+4.8),X(s*u),Y(y-4.8),'#82a6bc',2)
        for u in (-21.8,-20.85,-19.9,2.1,3.05,4):
            line(X(s*u),Y(y+4.8),X(s*u),Y(y-4.8),'#748fa1',2)
        for u in (26.7,37.3):
            part(s*u,y,3,3,COLOR['SPINDLE'])
        line(X(-40),Y(y),X(40),Y(y),WHITE,1.1,'13 3 2 3')
        circle(X(s*32),Y(y+4),7,WHITE,RUST,2.4)
        txt(X(s*-9),Y(y)+8,f'V{idx+1}   {NAMES[idx]}',20,INK,650,'middle')
    for j,(id,name) in enumerate([('ENC','编码器'),('BLDC','无刷电机'),('GEAR','行星减速器'),('BUSH','滑动轴承'),('SPOOL','卷线轮')]):
        x=90+j*174
        box(x,988,28,19,COLOR[id],3)
        txt(x+38,1004,name,17,INK,550)
    txt(90,1055,'白色圆点为盖板出线口中心投影。两侧绿色长板仅预留接线位置。',17,GREY)
    heading(980,202,'B','接口坐标  /  P00，+Y 朝向指根')
    table(980,240,640,['通道','指节','轴心 Y','输出方向','出线口 X / Y'],
          [(f'V{i+1}',j,f'{y:.2f}','−X' if s<0 else '+X',f'{s*32:+d}   /   {y+4:.2f}') for i,(j,y,s) in enumerate(zip(JOINTS,ROWS,SIDES))],
          [16,105,225,333,456])
    txt(980,585,'轴心 Z = −17.50，节距 11.50，机身名义间隔 1.50。',18,BLUE,550)
    txt(980,623,'掌侧夹条孔位 X = ±24，Y = 31.75、50，跨距 48 × 18.25。',18,BLUE,550)
    heading(980,696,'C','厚度分配  /  局部侧视')
    for i,(h,c,label) in enumerate([(18,'#c6d9e1','掌架 18'),(.5,WHITE,''),(16,BLUE,'舱体 16')]):
        y=[741,885,889][i]
        box(1010,y,285,h*8,c,1)
        if label:txt(1152,y+h*4+7,label,20,WHITE if i==2 else INK,650,'middle')
    box(1092,725,121,16,TEAL)
    box(1132,711,41,14,'#6d8592')
    for y,s in [(741,'+9.00   掌侧基面'),(885,'−9.00   手背基面'),(1017,'−25.50   盖外表面')]:
        line(1295,y,1330,y,GREY)
        txt(1341,y+6,s,17,INK,550)
    txt(1341,820,'间距 0.50',17,TEAL,600)
    txt(1341,941,'凸台局部贴合掌架',17,GREY)
    txt(980,1064,'含夹条锁紧件总厚度 38.30，未计外露导管和线束。',18,RUST,600)
    add('</svg>')


def budget():
    page(2,'从电机输出到指节行程','TENDON BUDGET')
    heading(60,204,'D','输出端支承  /  V4 局部轴向示意，沿输出方向为 +u')
    txt(1620,205,'MOONS’   ECP10030H12-S002   +   FS10-1024   +   PG10C-0256',18,TEAL,650,'end')
    X=lambda u:772+u*20
    for layer,a,b,d in SEG:
        if layer=='LEAD':d=.5
        box(X(a),385-10*d,(b-a)*20,20*d,COLOR[layer],1,INK,1.6)
    for a,b,d in [(25.2,28.2,3.02),(35.8,38.8,3.02),(29,35,3)]:
        box(X(a),385-d*10,(b-a)*20,d*20,COLOR['SPINDLE'],1,INK)
    for u in [7.4,11,14.6,18.2,21.8]:line(X(u),286,X(u),484,'#87a8b9',3)
    for u in [-21.8,-20.85,-19.9,2.1,3.05,4]:line(X(u),286,X(u),484,BLUE,3)
    line(80,385,1600,385,WHITE,1.5,'18 4 3 4')
    for u,s,c in [(-24.95,'ENC',WHITE),(-9,'Ø10   无刷电机',INK),(14.5,'256 ∶ 1',WHITE),(26.7,'B1',INK),(32,'R4',INK),(37.3,'B2',INK)]:
        txt(X(u),376,s,20,c,650,'middle')
    for u in (-27,24,29,35):line(X(u),244,X(u),283,GREY)
    horizontal(X(-27),X(24),260,'目录机身长度 51   /   内部分段仅用于占位')
    horizontal(X(29),X(35),260,'6')
    for u in (26.7,37.3):line(X(u),455,X(u),540,BLUE)
    horizontal(X(26.7),X(37.3),531,'支承跨距 10.6')
    txt(60,530,'减速轴、联轴台、Ø3 芯轴均为占位。卷轮固定、轴向止推、轴承座配合与抗扭结构待定。',18,RUST,600)
    heading(60,614,'E','由张开到屈曲  /  open → curl')
    data=list(travel())
    table(60,648,865,['指节','合计转角 °','收线 mm','卷轮转角 °','理想耗时 s'],
          [(j,f'{a:.2f}',f'{l:.2f}',f'{w:.2f}',f'{t:.3f}') for j,(a,l,w,t) in zip(JOINTS,data)],
          [20,170,350,530,708],47)
    txt(60,1014,'假定关节有效力臂 4.5 mm，线长变化 = 4.5 × 各关节角差之和（弧度）。',17,GREY)
    txt(60,1054,'线速按额定转速折算。忽略启停、线径、弹性与滑移，动画节拍另设。',17,GREY)
    heading(985,614,'F','单通道量级  /  匀速、无附加损耗')
    for i,(v,s) in enumerate([(f'{SPEED:.1f} mm/s','2π × 4 × 85.93 rpm ÷ 60'),
            (f'{TORQUE/R:.1f} N','191.1 mN·m ÷ 4 mm  理想线张力'),
            (f'{TORQUE/R/2:.1f} N','跨中单向加载时，每个支承反力')]):
        y=694+71*i
        txt(990,y,v,26,TEAL,700)
        txt(1196,y,s,17,INK,550)
        line(985,y+25,1620,y+25)
    box(985,898,635,170,PEACH,9)
    txt(1008,938,'输出轴径向上限 2 N，轴向上限 1 N',22,RUST,700)
    txt(1008,980,'必须把卷轮横向载荷传给两侧支承，实测剩余轴载荷。',17,INK)
    txt(1008,1014,'理想线张力不能直接换算成指尖力。两支承的承载能力、',17,INK)
    txt(1008,1045,'摩擦、磨损、预紧与传动效率仍需台架确认。',17,INK)
    add('</svg>')


def tests():
    page(3,'外置驱动与样机验证顺序','INTEGRATION')
    heading(60,205,'G','单路连接示意  /  六套独立回路，线序和接插件待确认')
    txt(1620,206,'电源、驱动器与控制器均在手外',18,TEAL,650,'end')
    for i,(x,name,s) in enumerate([(60,'12 V 直流母线','限流、急停与隔离'),(471,'三相无刷驱动 × 6','电流环与反馈输入'),
          (882,'两块转接板占位','每侧汇集三路引线'),(1293,'电机 + 增量编码器','减速后驱动卷轮')]):
        box(x,276,327,132,INK if i<2 else PALE,8)
        txt(x+164,329,name,21,WHITE if i<2 else INK,650,'middle')
        txt(x+164,371,s,17,'#b6d7dd' if i<2 else GREY,450,'middle')
        if i<3:
            line(x+327,341,x+405,341,TEAL,3)
            add(f'<path d="M{x+398} 334 l12 7 -12 7 Z" fill="{TEAL}"/>')
    for x,s in [(224,'外部供电'),(635,'外部驱动'),(1046,'跨腕线束'),(1457,'舱内机组')]:txt(x,258,s,16,BLUE,550,'middle')
    line(1457,409,1457,449,TEAL,2.5)
    line(1457,449,635,449,TEAL,2.5)
    line(635,449,635,412,TEAL,2.5)
    add(f'<path d="M628 419 l7 -12 7 12 Z" fill="{TEAL}"/>')
    txt(1046,478,'增量位置反馈   /   上电需回零，指节角仍需独立测量',17,TEAL,600,'middle')
    txt(60,463,'相线与信号线分组并做腕部应变释放。',17,GREY)
    heading(60,546,'H','先验证单路，再扩展到整手')
    table(60,582,1560,['顺序','操作与范围','记录项目与放行条件'],[
        ['01   复核接口','索取厂图，复测减速轴、止口、引线及夹持面。','重建轴端和联接，核对轴向长度、跳动与紧固工具空间。'],
        ['02   支承试装','组装双轴承、芯轴与卷轮，暂不穿绳。','手转不卡滞，检查防滑、防窜和径向载荷传递，再装电机。'],
        ['03   穿绳回弹','先试食指，再试拇指两路。配置导管与独立回位件。','测力臂、预紧、滞回和相互牵连，确认松绳时能完整回位。'],
        ['04   单路台架','带防护隔离，验证断能、限位和反馈后低速空载试转。','分级加载，记录温升、轴载荷、收线量和断电后残余夹持力。'],
        ['05   整手联调','分组上电，先空手再用带测力装置的替代物。','复测六路并发电流、热积累、干涉与磨耗，评估故障释放。']
    ],[18,244,922],62)
    box(60,965,1560,108,PEACH,8)
    txt(82,1007,'试验前必须解决的缺口',21,RUST,700)
    txt(382,1006,'厂家页面的堵转电流数据不一致。需书面确认驱动、电流限制、换相方式、编码器电平与热降额。',18,INK,500)
    txt(382,1044,'导向、回位、接线和安全机构尚未定型。任一异常先停止加载并安全卸力，禁止用人手试夹。',18,INK,500)
    add('</svg>')


def pdf():
    svg.clear()
    plan()
    budget()
    tests()
    html="""<!doctype html><meta charset="utf-8"><title>DH16-R2 / 手背驱动舱方案评审</title>
    <style>@page{size:420mm 297mm;margin:0}body{margin:0}
    svg{display:block;width:420mm;height:296.95mm;break-after:page;font-family:Arial,"PingFang SC","Noto Sans CJK SC",sans-serif}
    svg:last-child{break-after:auto}</style>""" + ''.join(svg)
    with sync_playwright() as p:
        opts={} if Path(p.chromium.executable_path).exists() else {'channel':'chrome'}
        browser=p.chromium.launch(headless=True,**opts)
        sheet=browser.new_page(offline=True)
        sheet.set_content(html)
        sheet.evaluate('document.fonts.ready')
        sheet.pdf(path=str(OUT/'drive.pdf'),print_background=True,prefer_css_page_size=True)
        browser.close()
    pages=PdfReader(OUT/'drive.pdf').pages
    assert len(pages)==3
    for i,p in enumerate(pages):
        assert 'DH16' in p.extract_text() and abs(float(p.mediabox.width)*25.4/72-420)<1


if __name__=='__main__':
    cad()
    pdf()
