"""DH16 dorsal cassette design study. All positions in P00 frame, mm.

Only the nominal Ø10 x 51 body and drive type come from the MOONS
ECP10030H12-S002 + FS10-1024 + PG10C-0256 listing. Section lengths, seats,
coupler and lead terminals are design envelopes, not an OEM interface drawing.
"""
from functools import lru_cache
import math

import cadquery as cq

Z = -17.5
ROWS = (66.25, 54.75, 43.25, 31.75, 20.25, 8.75)
SIDES = (-1, -1, -1, 1, 1, 1)
NAMES = ('小指', '无名指', '中指', '食指', '拇指对掌', '拇指屈曲')
MOTOR = "ECP10030H12-S002 / FS10-1024 / PG10C-0256"
SPOOL_RADIUS = 4.0
SPOOL_X = 32.0
MOUNTS = tuple((x,y) for x in (-24,24) for y in (31.75,50))
COVER_BOLTS = tuple((x,y) for x in (-41,41) for y in (5,37.5,70))


def box(w,l,h,x,y,z,r=0):
    a = cq.Workplane('XY').box(w,l,h)
    if r:
        a = a.edges('|Z').fillet(r)
    return a.val().translate((x,y,z))


def cx(r,u,v,y=0,z=0):
    return cq.Solid.makeCylinder(r,v-u,(u,y,z),(1,0,0))


def cz(r,u,v,x=0,y=0):
    return cq.Solid.makeCylinder(r,v-u,(x,y,u))


def socket(x,y,z,d,depth):
    return (cq.Workplane('XY').polygon(6,d).extrude(depth)
            .val().translate((x,y,z)))


@lru_cache(maxsize=1)
def module():
    # Along +X in the channel frame. At X=24 the nominal drive ends.
    # Keep the spindle independently supported on both sides of the drum.
    encoder = cx(4.85,-27,-26.25).fuse(cx(5,-26.25,-23.3),cx(4.84,-23.3,-22.9))
    motor = cx(5,-22.9,5)
    for x in (-21.8,-20.85,-19.9,2.1,3.05,4):
        motor = motor.cut(cx(5.2,x,x+.34).cut(cx(4.84,x-.1,x+.50)))
    gear = cx(4.85,5,5.55).fuse(cx(5,5.55,23.25),cx(4.65,23.25,24))
    for x in (7.4,11,14.6,18.2,21.8):
        gear = gear.cut(cx(5.2,x,x+.21).cut(cx(4.87,x-.1,x+.35)))
    # Simplified stepped arbor and drive dog, no OEM spline or thread implied.
    shaft = cx(1,24,24.35).fuse(cx(2.4,24.35,24.95),cx(1.5,24.95,39.15))
    bearing = cx(3.5,25.2,28.2).cut(cx(1.51,25,28.4))
    drum = cx(4,29,35).fuse(cx(5.1,29,29.7),cx(5.1,34.3,35)).clean()
    drill = [cx(1.5,28,36)]
    for angle in (0,72,144,216,288):
        a=math.radians(angle)
        drill.append(cx(.55,28.9,35.1,3*math.cos(a),3*math.sin(a)))
    # Radial witness groove at one rim to make spool rotation legible.
    drill.append(cz(.46,-6,-3.95,34.65,0))
    drum = drum.cut(*drill)

    return [
        ('E','磁编码器包络',encoder,'#175365','encoder',[-16,0,-24]),
        ('M','无刷电机包络',motor,'#A1B4C0','motor',[0,0,-24]),
        ('G','四级行星减速器包络',gear,'#526C80','gear',[12,0,-24]),
        ('S','联轴及支承芯轴',shaft,'#D2DDEA','rotor',[17,0,-24]),
        ('B1','内侧滑动轴承',bearing,'#B78B53','bearing',[22,0,-24]),
        ('W','卷线轮',drum,'#F37C25','rotor',[29,0,-24]),
        ('B2','外侧滑动轴承',bearing.translate((10.6,0,0)),'#B78B53','bearing',[36,0,-24]),
        ('F','引线接出区',box(4.6,5,.5,-29.3,0,0,.24),'#E2A243','board',[-21,0,-24]),
    ]


def shell():
    # Inward tray, dorsal lid, split bearing saddles and cable egress.
    bottom = box(86,72,2,0,37.5,-10.5,3)
    lid = box(86,72,1.5,0,37.5,-24.75,3)
    wall = box(86,72,12.5,0,37.5,-17.75,3).cut(box(83,69,15,0,37.5,-17.75,2))
    # The distal exit opens a path for an external controller harness.
    wall=wall.cut(box(10,6,4,-34,2,-17.5))
    posts=[cz(1.82,-24,-11,x,y) for x,y in COVER_BOLTS]
    bosses=[cz(4,-10,-9,x,y) for x,y in MOUNTS]
    bottom=bottom.fuse(wall,*posts,*bosses)
    cradle,cap=[],[]
    # Top and bottom clamps are integral with the tray and cover respectively.
    for sign,ys in ((1,ROWS[3:]),(-1,ROWS[:3])):
        middle=ys[1]
        for x,width,bore in ((-14,3,5),(16,3,5),(26.7,2.8,3.5),(37.3,2.8,3.5)):
            x=x*sign
            cutters=[cx(bore,x-3,x+3,y,Z) for y in ys]
            h=33.7
            cradle.append(box(width,h,6,x,middle,-14.44).cut(*cutters))
            cap.append(box(width,h,6.5,x,middle,-20.81).cut(*cutters))
    # Lead breakout landings. Board underside at Z -18, top rests on stand.
    for sign,y in ((1,ROWS[4]),(-1,ROWS[1])):
        for yy in (y-12,y+12):
            cradle.append(box(5,3,5.56,-35.3*sign,yy,-14.22))
    bottom=bottom.fuse(*cradle)
    lid=lid.fuse(*cap)
    bottom=bottom.cut(*[cz(1.5,-11.6,-8.9,x,y) for x,y in MOUNTS],
                      *[cz(.85,-24.1,-16,x,y) for x,y in COVER_BOLTS])
    holes=[]
    for x,y in COVER_BOLTS:
        holes += [cz(.99,-26,-23.9,x,y),cz(1.7,-26,-24.62,x,y)]
    for sign,y in zip(SIDES,ROWS):
        holes.append(box(3.5,2.3,3,sign*32,y+4,-24.75,1.05))
        holes.append(box(19.0,4.4,3,-sign*2.5,y,-24.75,2.05))
        holes.append(box(9,4.4,3,sign*10,y,-24.75,2.05))
    lid=lid.cut(*holes)
    return bottom.clean(),lid.clean()


def build():
    parts=[]
    def put(id,name,s,color,kind,move,ch=-1):
        solids=s.Solids()
        if len(solids)!=1 or not s.isValid():
            raise ValueError((id,len(solids),'bad cassette solid'))
        p=dict(id='V'+id,name=name,shape=solids[0],color=color,kind=kind,
               channel=ch,move=move)
        if kind=='rotor':
            p['spin']=[SPOOL_X*SIDES[ch],ROWS[ch],Z]
        parts.append(p)

    tray,cover=shell()
    put('Base','分体驱动托架',tray,'#203B4D','tray',[0,0,-12])
    for i,(x,y) in enumerate(MOUNTS,1):
        pad=box(22,6,2,x,y,10,1.6).cut(cz(1.68,8,12,x,y))
        bolt=cz(1.5,-11.3,11,x,y).fuse(cz(2.55,11,12.8,x,y)).cut(socket(x,y,11.9,2.65,1.2))
        put(f'Plate{i}','掌侧夹条 '+str(i),pad,'#5A798A','tray',[0,0,13])
        put(f'Clamp{i}','夹条锁紧件 '+str(i),bolt,'#B4C6CE','screw',[0,0,40])
    for i,(sg,y) in enumerate(zip(SIDES,ROWS)):
        for suffix,name,shape,color,kind,move in module():
            s=shape if sg==1 else shape.rotate((0,0,0),(0,0,1),180)
            s=s.translate((0,y,Z))
            put(f'{i+1}{suffix}',NAMES[i]+' · '+name,s,color,kind,[sg*move[0],0,move[2]],i)
    for i,(sg,y) in enumerate(((1,ROWS[4]),(-1,ROWS[1])),1):
        pcb=box(7.4,32,1,-sg*35.3,y,Z,.95)
        put(f'IO{i}','线束转接板占位 '+str(i),pcb,'#197A70','board',[sg*-9,0,-23])
    put('Lid','手背开窗压盖',cover,'#326573','cover',[0,0,-48])
    for i,(x,y) in enumerate(COVER_BOLTS,1):
        bolt=cz(.83,-24.62,-17.25,x,y).fuse(cz(1.52,-25.48,-24.62,x,y))
        bolt=bolt.cut(socket(x,y,-26,1.68,1.1))
        put(f'Lock{i}','背盖锁紧件 '+str(i),bolt,'#BCCAD0','screw',[0,0,-62])
    return parts


if __name__=='__main__':
    print(len(build()),'cassette shapes')
