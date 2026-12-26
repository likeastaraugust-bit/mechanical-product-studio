"""DH16 R1 palm retrofit, nominal mounting study. Lengths in mm."""
from common import *
from functools import lru_cache
from itertools import combinations
from math import sqrt

PCD=12.
EAR_HOLE=1.60
SHANK=1.35
BITE=1.05

def centers():return tuple(yz(PCD/2,a) for a in (0,120,240))

CROSS_Y=(-16,-21)
R1_AXIS=(33.,86.,0.)
Z=(0.,0.,1.)
Y=(0.,1.,0.)

def mount_holes(s,a,b):
    return s.cut(*(xc(EAR_HOLE/2,a-.2,b+.2,y,z) for y,z in centers())).clean()

def crossholes(s):
    return s.cut(*(cq.Solid.makeCylinder(1.1,20,(-9,y,-10),Z) for y in CROSS_Y)).clean()

def palm():
    # Trim only the old index fork above the Y = 75 datum of R1.
    raw=source('P00').translate(tuple(-v for v in R1_AXIS))
    base=raw.cut(box(-8.1,8.1,-11,10,-7,7)).clean()
    slot=box(-12.1,-5.9,-24.1,-9,-4.1,4.1)
    return crossholes(base.cut(slot))

def fixed_ear(radius=8.0):
    # Withdraw in +Y before removing the three axial fasteners.
    plate=xc(radius,-12,-9.5).fuse(box(-12,-9.5,-10,0,-radius,radius)).clean()
    tongue=box(-12,-6,-24,-10,-4,4)
    return crossholes(mount_holes(plate.fuse(tongue),-12,-9.5))

def phalanx(radius=8.0):
    # Preserve the two R1 distal cheeks, including the pivot at y=39.
    distal=source('F39').cut(box(-10,10,-10,26,-10,10))
    profile=[(-7.8,11),(12,11),(12,14),(7.8,21),(7.8,27),(-7.8,27)]
    web=(cq.Workplane('XY',origin=(0,0,-6)).polyline(profile).close()
         .extrude(12).edges('|Z').fillet(1.5).edges('not |Z').fillet(1.5).val())
    ear=xc(radius,9.5,12).fuse(box(9.5,12,0,13,-radius,radius)).clean()
    body=ear.fuse(web).fuse(distal).clean()
    return mount_holes(body,9.5,12)

def retainer(y,z,side):
    # Nominal shank + low socket head. No thread, grade or torque implied.
    cap=xc(1.25,12,12.7)
    socket=cq.Workplane('YZ',origin=(12.35,0,0)).polygon(6,1.2).extrude(.5).val()
    screw=cap.cut(socket).fuse(xc(SHANK/2,9.5-BITE,12)).clean()
    if side<0: screw=screw.rotate(ORIGIN,Y,180)
    return screw.translate((0,y,z))

def original_digits():
    model=read(REF/'kinematics.json')
    nodes={p['id']:p for p in model['parts']}
    @lru_cache(None)
    def geometry(code):return source(code)
    for id,node in nodes.items():
        if id in ('P','I1','I1p'):continue
        s=geometry(node['key'])
        ancestor=node
        while ancestor['id']!='P':
            i=ancestor['id']
            if i[0]=='T' and not i.endswith('p'):
                s=rx(s,model['poses']['open'][4][int(i[1])-1])
            for axis,field in ((Y,'twist'),(Z,'rz')):
                if ancestor[field]: s=s.rotate(ORIGIN,axis,ancestor[field])
            s=s.translate(tuple(ancestor['offset']))
            ancestor=nodes[ancestor['parent']]
        s=s.translate(tuple(-v for v in R1_AXIS))
        out=id.startswith('I')
        yield part(id,node['name'],s,node['color'],'digit' if out else 'context',
                   'output' if out else 'fixed')

def build():
    parts=[part('P3','改装掌架',palm(),'#234761','mount'),
           part('FIXEAR','可拆固定耳',fixed_ear(),'#537789','mount'),
           part('IF3','食指近节及输出耳',phalanx(),'#c6d5df','mount','output')]
    for side,tag,title,motion in ((-1,'K','固定','fixed'),(1,'U','输出','output')):
        for n,(y,z) in enumerate(centers(),1):
            parts.append(part(tag+str(n),title+'侧锁紧件 '+str(n),retainer(y,z,side),
                              '#ed9035','mount',motion))
    for n,y in enumerate(CROSS_Y,1):
        pin=cq.Solid.makeCylinder(1.09,18,(-9,y,-9),Z)
        parts.append(part('Z'+str(n),'插座横销 '+str(n)+'（止退待定）',pin,'#ed9035','mount'))
    return parts+list(original_digits())

def _aabb_gap(a,b):
    return sqrt(sum(max(0,getattr(a,u+'min')-getattr(b,u+'max'),
                        getattr(b,u+'min')-getattr(a,u+'max'))**2 for u in 'xyz'))

@lru_cache(2048)
def _bb(s):return s.BoundingBox()

def _overlap(a,b):
    # BRep distance excludes separated bounding boxes and near misses before Boolean.
    if _aabb_gap(_bb(a),_bb(b))>1.e-6 or a.distance(b)>1.e-6:
        return 0.
    return a.intersect(b).Volume()

def _closest(a,others):
    ba=_bb(a)
    best=(1.e9,'')
    for lb,k in sorted((_aabb_gap(ba,_bb(b)),k) for k,b in others.items()):
        if lb>=best[0]-1.e-7:break
        best=min(best,(a.distance(others[k]),k))
    return [round(best[0],6),best[1]]

def check():
    parts=build()
    q={p['id']:p['shape'] for p in parts}
    stat={p['id']:p['shape'] for p in parts if p['motion']=='fixed'}
    held={p['id']:p['shape'] for p in parts if p['group']=='context' or p['id']=='P3'}
    output={p['id']:p['shape'] for p in parts if p['motion']=='output'}
    blank=xc(9,-9.5,9.5)
    drilled=blank.cut(*(xc(.7,8.3,10,y,z) for y,z in centers()),
                      *(xc(.7,-10,-8.3,y,z) for y,z in centers())).clean()
    errors=[]
    def inspect(label,a,b):
        volume=_overlap(a,b)
        if volume>1.e-6:errors.append([label,round(volume,7)])
    for i,j in combinations(q,2):
        inspect([0,i,j],q[i],q[j])
    for i,s in q.items():
        # Each flange pattern rotates together with the corresponding fastener.
        inspect([0,i,'envelope'],s,drilled if i[0] in ('K','U') else blank)
    step=5
    angles=list(range(0,76,step))
    turning=[]
    for a in angles:
        rotated={k:rx(s,a) for k,s in output.items()}
        for k,s in rotated.items():
            for j,t in stat.items():
                if a:inspect([a,k,j],s,t)
            if a and not k.startswith('U'):inspect([a,k,'envelope'],s,blank)
        near=_closest(rotated['IF3'],stat)
        turning.append([a,*near])
    # +Z cross-pin withdrawal. Keep the removed pins at their lifted pose.
    pins={k:q[k] for k in ('Z1','Z2')}
    pin_lift=list(range(0,21,2))
    for d in pin_lift:
        for k,s in pins.items():
            moved=s.translate((0,0,d))
            for j,t in {**q,'envelope':blank}.items():
                if j not in pins:inspect(['pin',d,k,j],moved,t)
    held.update({k:s.translate((0,0,20)) for k,s in pins.items()})
    poses=[(0,d) for d in range(0,29,2)]+[(d,28) for d in range(2,33,2)]
    module={i:s for i,s in {**q,'envelope':drilled}.items() if i not in held}
    for x,y in poses:
        for i,s in module.items():
            moved=s.translate((x,y,0))
            for j,t in held.items():inspect(['withdraw',x,y,i,j],moved,t)
    # At the open pose, remove K/U by 5.5 each, then carry each with
    # its respective plate for a further 12 mm away from the envelope.
    screw_stroke=[n/2 for n in range(1,12)]
    ear_stroke=list(range(1,13))
    for bolt,ear in [(d,0) for d in screw_stroke]+[(5.5,d) for d in ear_stroke]:
        moved={}
        for k,s in module.items():
            direction=0 if k=='envelope' else (1 if k in output else -1)
            dx=direction*(ear+(bolt if k[0] in ('K','U') else 0))
            moved[k]=s.translate((32+dx,28,0))
            for j,t in held.items():inspect(['axial',bolt,ear,k,j],moved[k],t)
        for i,j in combinations(moved,2):
            if not ear and i[0] not in ('K','U') and j[0] not in ('K','U'):continue
            if ear and ((i in output)==(j in output)) and 'envelope' not in (i,j):continue
            inspect(['axial',bolt,ear,i,j],moved[i],moved[j])
    details={
        'units':'mm, deg, mm³',
        'basis':'DH16 R1 open, origin (33,86,0), +X. Rigid straight I2/I3. Other digits fixed.',
        'scope':'BRep nominal geometry. Ø18 × 19 cylinder, with Ø1.4 × 1.2 flange holes for K/U. No internal or structural verification.',
        'parts_excluding_module':len(parts),
        'pose_zero_pairs':len(q)*(len(q)-1)//2,
        'module_to_palm':round(blank.distance(held['P3']),6),
        'module_to_middle':_closest(blank,{k:s for k,s in held.items() if k.startswith('M')}),
        'module_to_thumb':_closest(blank,{k:s for k,s in held.items() if k.startswith('T')}),
        'tab_to_palm':round(q['FIXEAR'].distance(q['P3']),6),
        'fixed_screws_to_palm_and_context':{k:_closest(q[k],held) for k in ('K1','K2','K3')},
        'angles_deg':angles,
        'IF3_to_fixed_excluding_module_deg_gap_part':turning,
        'withdraw_relative_xy_mm':poses,
        'cross_pin_lift_z_mm':pin_lift,
        'KU_stroke_each_side_mm':screw_stroke,
        'ear_stroke_each_side_carrying_screws_mm':ear_stroke,
        'mount_parameters_mm':dict(PCD=PCD,EAR_HOLE=EAR_HOLE,SHANK=SHANK,BITE=BITE),
        'cross_pins':'Ø2.2 holes at (-9,-16) and (-9,-21), parallel Z. Ø2.18 x 18 pins, retention and tolerances TBD.',
        'sensitivity_test':'Alternative R8.2 heads tested for rebuild only',
        'sensitivity_volume_mm3':[round(s.Volume(),4) for s in (fixed_ear(8.2),phalanx(8.2)) if s.isValid() and len(s.Solids())==1],
        'positive_interferences_gt_1e-6_mm3':errors,
    }
    assert len(details['sensitivity_volume_mm3'])==2
    write(ROOT/'mount-check.json',details)
    print(json.dumps(details,ensure_ascii=False))
    if errors:raise RuntimeError(errors)

if __name__=='__main__':check()
