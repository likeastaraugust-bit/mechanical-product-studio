"""J1 candidate geometry. One local frame for the armature, bearings and interfaces."""
from common import *
import planet

def slot_disc(ro,ri,a,b,n,start,section):
    def arc(r,l,u):
        def at(t):return cq.Vector(a,*yz(r,t))
        return cq.Edge.makeThreePointArc(at(l),at(.5*(l+u)),at(u))
    d=section*180/n
    outer=arc(ro,start-d,start+d)
    inner=arc(ri,start+d,start-d)
    edges=[outer,cq.Edge.makeLine(outer.endPoint(),inner.startPoint()),inner,cq.Edge.makeLine(inner.endPoint(),outer.startPoint())]
    return cq.Solid.extrudeLinear(cq.Wire.assembleEdges(edges),[],(b-a,0,0))

def check(cfg):
    p=cfg['interfaces'];d=cfg['envelope'];m=cfg['motor']
    if not (17.8<=d['diameter']<=18.6 and d['length']==19.0 and 14.6<=d['output_face_diameter']<=15.3):
        raise ValueError('Outside the J1 mount family. Re-layout the interfaces and internal stack.')
    if not (11.1<=p['pcd']<=12.6 and 0<p['pin_diameter']<p['socket_diameter']<=p['ear_bore']<=1.85 and 0<p['engagement']<p['socket_depth']<1.42):
        raise ValueError('Invalid pilot depth or fit')
    if p['pcd']+p['socket_diameter']+.6>d['output_face_diameter']:raise ValueError('Insufficient rim')
    if not (0<cfg['motion']['bend_deg']<=75 and cfg['motion']['cycle_s']>=3):
        raise ValueError('Outside checked range')
    if not (m['slots']==9 and m['poles']==8 and 3.8<m['rotor_radius']<m['stator_inner_radius']<=4.85 and m['stator_inner_radius']>=4.45):
        raise ValueError('Check the motor air gap and slot design')
    if cfg['gearing']!={'sun':18,'planet':18,'ring':54,'module':0.25,'count':3}:
        raise ValueError('Tooth changes require a new mesh and shaft layout')

def build(cfg):
    check(cfg)
    p=cfg['interfaces'];d=cfg['envelope'];mot=cfg['motor']
    a=d['length']/2
    out=[]
    def add(i,n,s,c,g,m='fixed',dx=0):out.append(part(i,n,s,c,g,m,dx))
    blue='#274963';iron='#7290a6';silver='#c4d6e0';gold='#e7a346';teal='#137f79'
    def face(ro,x0,x1,sg):
        full=xc(ro,x0,x1)
        span=(-a-.1,-a+p['socket_depth']) if sg<0 else (a-p['socket_depth'],a+.1)
        holes=[xc(p['socket_diameter']/2,*span,*yz(p['pcd']/2,t)) for t in [0,120,240]]
        return full.cut(*holes)
    cap=face(d['diameter']/2,-a,-7.95,-1)
    add('CAP','固定端盖',cap,blue,'case',dx=-25)
    # Off-axis radial lead exit is an allowance, not a complete harness.
    sleeve=ring(d['diameter']/2,8.12,-7.95,7.65)
    sleeve=sleeve.cut(box(-7.92,-6.49,-10,-7.75,-1.8,1.8))
    for x in [-5.9,-5.38,-4.86,4.3,4.82]:
        sleeve=sleeve.cut(ring(9.6,d['diameter']/2-.12,x,x+.19))
    sleeve=sleeve.fuse(ring(d['diameter']/2,7.74,7.65,9.12)).clean()
    add('SHELL','主壳体与引线窗口',sleeve,'#2d596e','case',dx=-34)
    # The flux target sits on the rear shaft directly opposite the sensing IC.
    board=xc(7.75,-7.95,-7.50)
    add('PCB','驱动及反馈板占位',board,teal,'sensor',dx=-19)
    add('ENC','轴端磁角度传感器',box(-7.5,-7.06,-1.25,1.25,-1.25,1.25),'#233845','sensor',dx=-19)
    for i,t in enumerate([0,60,120,180,240,300],1):
        add('IC'+str(i),'功率元件占位 '+str(i),rx(box(-7.5,-6.68,4.0,6.65,-1.32,1.32),t),'#283946','sensor',dx=-19)
    add('MAG','输入轴反馈磁靶',xc(1.66,-6.84,-6.45),'#b65235','motor','input',-14)
    add('SHAFT','转子轴',xc(1,-6.45,3.81),silver,'motor','input',-9)
    for i,(u,v,shift) in enumerate([(-6.32,-5.12,-13),(-.26,.86,-3)],1):
        add('END'+str(i),'电机轴承座 '+str(i),ring(8.12,2.42,u,v),iron,'motor',dx=shift)
        add('J'+str(i),'输入轴承外圈 '+str(i),ring(2.42,1.56,u,v),'#384f61','motor',dx=shift)
        add('J'+str(i)+'I','输入轴承内圈 '+str(i),ring(1.53,1,u,v),gold,'motor','input',shift)
    # Nine stator teeth pass through rectangular copper winding packs.
    stator=ring(8.12,7.22,-5,-.4)
    teeth=[]
    for i in range(mot['slots']):
        t=40*i
        teeth.append(rx(box(-4.72,-.68,4.85,7.35,-.46,.46),t))
        teeth.append(slot_disc(4.97,mot['stator_inner_radius'],-4.72,-.68,9,t,.83))
        w=(cq.Workplane('XY').box(4.58,1.80,2.96).edges('|Y').fillet(.26).val()
           .translate((-2.70,6.10,0)).cut(box(-4.78,-.62,5,7.3,-.53,.53)))
        add('W'+str(i+1),'定子绕组 '+str(i+1),rx(w,t),'#d67b3c','motor',dx=-8)
    stator=stator.fuse(*teeth).clean()
    add('STATOR','九槽定子铁芯',stator,'#516676','motor',dx=-8)
    add('HUB','转子轭铁',ring(3.58,1,-4.9,-.46),'#40506a','motor','input',-5)
    for j in range(mot['poles']):
        add('PM'+str(j+1),'转子磁极 '+str(j+1),slot_disc(mot['rotor_radius'],3.58,-4.9,-.46,8,45*j,.92),
            '#287b99' if j%2 else '#c5553c','motor','input',-5)
    out+=planet.build()
    # Output pins are retained by the carrier flange. No rolling elements are modelled.
    disk=xc(7.02,4,5.33)
    for t in (60,180,300):
        disk=disk.cut(xc(1.38,3.97,5.5,*yz(4.4,t)))
    for i,t in enumerate((0,120,240),1):
        y,z=yz(4.5,t)
        disk=disk.cut(xc(.70,3.9,5.4,y,z))
        add('PIN'+str(i),'行星销 '+str(i),xc(.70,.95,5.33,y,z),gold,'output','output',6)
    add('CARRIER','三臂行星架',disk,'#e19838','output','output',6)
    add('BOSS','输出轮毂',xc(3.75,5.33,7.65),'#ae6940','output','output',9)
    add('SEAT','输出支承座',ring(8.12,6.5,5.47,7.53),blue,'support',dx=13)
    add('BRGO','输出轴承外圈',ring(6.5,5.28,5.47,7.53),iron,'support',dx=13)
    add('BRGI','输出轴承内圈',ring(5.24,3.75,5.47,7.53),silver,'support','output',13)
    flange=face(d['output_face_diameter']/2,7.65,a,1)
    for t in (60,180,300):
        flange=flange.cut(xc(1.2,8.84,9.62,*yz(4.55,t)))
    flange=flange.cut(xc(2.43,9.12,9.66))
    add('FLANGE','运动输出法兰',flange,'#26a48e','output','output',18)
    return out

