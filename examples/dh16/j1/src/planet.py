"""Independent index MCP study. Straight spur gears, dimensions in mm.
X is the common axis. Angles start at +Y and increase towards +Z.
Run this file to recheck the nominal meshes and write gear-check.json.
"""
from functools import lru_cache
from math import cos, sin, tan, pi, comb, sqrt, radians, degrees, atan, ceil
import numpy as np
import cadquery as cq
from common import ROOT, X, rx, yz, part, write

M, PRESSURE = 0.25, radians(20.)
EXT, INT = 18, 54
CARRIER_R, RIM_R = M*EXT, 8.12
X0, WIDTH = 1., 2.8
THIN = .02  # pitch thickness reduction per gear, divided equally across both flanks
PINS = (0.,120.,240.)
PHASE = {'SUN':0., 'PL':180./EXT, 'RING':180./INT}


def point(radius, angle):
    return cq.Vector(X0, radius*cos(angle), radius*sin(angle))


@lru_cache(None)
def tooth(n, thin=THIN):
    """One external tooth or one internal space, traversed counterclockwise.
    Use one sixth-degree Bézier interpolation in roll angle per flank.
    Below the external base circle the root is simplified to a radial line.
    """
    internal = n == INT
    pitch = M*n/2
    base = pitch*cos(PRESSURE)
    low = pitch - M*(1 if internal else 1.25)
    high = pitch + M*(1.25 if internal else 1)
    # Start just above the base circle to avoid a zero derivative at roll = 0.
    start = max(low,base*sqrt(1+.015**2))
    t0,t1 = (sqrt((r/base)**2-1) for r in (start, high))
    half = pi/(2*n) + (thin if internal else -thin)/(2*pitch)
    def angle(t):
        return half + tan(PRESSURE)-PRESSURE - (t-atan(t))
    def flank(sign):
        order = 6
        u = np.linspace(0,1,order+1)
        coeff = np.array([comb(order,k)*u**k*(1-u)**(order-k)
                          for k in range(order+1)]).T
        samples = [point(base*sqrt(1+t*t),sign*angle(t)).toTuple()[1:]
                   for t in t0+u*(t1-t0)]
        poles = [cq.Vector(X0,y,z) for y,z in np.linalg.solve(coeff,samples)]
        return cq.Edge.makeBezier(poles if sign < 0 else poles[::-1])
    def arc(r,a,b):
        return cq.Edge.makeThreePointArc(point(r,a),point(r,(a+b)*.5),point(r,b))
    a,b = angle(t0),angle(t1)
    edges = [flank(-1),arc(high,-b,b),flank(1)]
    if low < start:
        edges.insert(0,cq.Edge.makeLine(point(low,-a),point(start,-a)))
        edges.append(cq.Edge.makeLine(point(start,a),point(low,a)))
    edges.append(arc(low,a,2*pi/n-a))
    return tuple(edges)


@lru_cache(None)
def profile(n, thin=THIN):
    return cq.Wire.assembleEdges([rx(edge,i*360/n)
                                  for i in range(n) for edge in tooth(n,thin)])


def blank(n, radius, thin=THIN):
    outside,inside = profile(n,thin),cq.Wire.makeCircle(radius,(X0,0,0),X)
    if n == INT:
        outside,inside = inside,outside
    return cq.Solid.extrudeLinear(outside,[inside],(WIDTH,0,0))


def build(thin=THIN):
    ring = rx(blank(INT,RIM_R,thin),PHASE['RING'])
    sun = rx(blank(EXT,1.,thin),PHASE['SUN'])
    planet = rx(blank(EXT,.72,thin),PHASE['PL'])
    result = [part('RING','固定内齿圈',ring,'#355368','gear','fixed'),
              part('SUN','输入太阳轮',sun,'#ef9a35','gear','input')]
    for i,beta in enumerate(PINS,1):
        shape = planet.translate((0,*yz(CARRIER_R,beta)))
        result.append(part(f'PL{i}',f'行星轮 {i}',shape,'#a4c5d9','gear','planet'))
    return result


def section(shape):
    """All gears are constant extrusions. Read the full transverse end face."""
    faces = [f for f in shape.Faces() if abs(f.Center().x-X0)<1.e-6]
    assert len(faces)==1 and len(faces[0].Wires())==2
    return faces[0]


def check():
    """Distances of actual OCCT faces in a frame rotating with the carrier.

    For three equally spaced pins and multiples of 3 teeth, rotating by 120°
    maps each mesh to the next. The repeated period in carrier angle is 360/54°.
    """
    parts=build()
    faces={p['id']:section(p['shape']) for p in parts}
    fixed,sun=faces['RING'],faces['SUN']
    planet=faces['PL1'].translate((0,-CARRIER_R,0))
    assert EXT%3==0 and INT%3==0 and INT==3*EXT
    initial={}
    for i,beta in enumerate(PINS,1):
        pin=faces[f'PL{i}']
        y,z=yz(CARRIER_R,beta)
        assert (pin.Center()-cq.Vector(X0,y,z)).Length<1.e-7
        initial[f'PL{i}']={'center_yz_mm':[y,z],
                           'SUN_mm':sun.distance(pin),'RING_mm':fixed.distance(pin)}
    adjacent=CARRIER_R*sqrt(3)-2*M*(EXT/2+1)
    assert adjacent>0
    count=72
    samples=[]
    for a in np.linspace(0.,360./INT,count+1):
        # Global gear angles (4a,0,-2a) less carrier angle a.
        pin=rx(planet,-3*a).translate((0,CARRIER_R,0))
        samples.append([float(a),rx(sun,3*a).distance(pin),rx(fixed,-a).distance(pin)])
    assert np.allclose(samples[0][1:],samples[-1][1:],atol=1.e-6)
    # A change in distance cannot exceed the sum of the two rigid-body
    # displacements. Use all points, outer radii, and the nearest sample.
    half_step=pi/(INT*count)
    tip=M*(EXT/2+1)
    report={}
    for i,(mesh,speed) in enumerate([('SUN-PL',6*tip),('RING-PL',RIM_R+3*tip)],1):
        row=min(samples,key=lambda r:r[i])
        lower=row[i]-speed*half_step
        assert lower>1.e-4
        report[mesh]={'sample_min_mm':row[i], 'sample_min_at_output_deg':row[0],
                      'max_motion_from_nearest_sample_mm':speed*half_step,
                      'estimated_floor_mm':lower}
    # A second thickness is modelled separately, never substituted in the assembly.
    variant=build(.016)
    vr,vs,vp=[section(p['shape']) for p in variant[:3]]
    delta=[vs.distance(vp),vr.distance(vp)]
    assert min(delta)>0 and max(delta)<min(samples[0][1:])
    result={
        'scope':'原创数字样件。仅校核名义齿形啮合，不含制造误差、轴承游隙、受载变形和强度校核。',
        'model':'直齿。单侧渐开线按展角用六次贝塞尔曲线插值，外齿轮近基圆至齿根采用径向直线，未作刀具过渡圆角。',
        'geometry':{'module_mm':M,'pressure_deg':degrees(PRESSURE),
                    'teeth':{'SUN':EXT,'PL':EXT,'RING':INT},
                    'pitch_diameters_mm':[M*EXT,M*EXT,M*INT],
                    'bore_mm':{'SUN':2.,'PL':1.44},'ring_OD_mm':2*RIM_R,
                    'X_mm':[X0,X0+WIDTH],'pitch_backlash_per_mesh_mm':2*THIN,
                    'phase_from_Y_to_Z_deg':PHASE,
                    'phase_definition':'SUN 与 PL 取齿厚中线，RING 取齿槽中线。'},
        'movement':'输出架转 a 时，太阳轮转 4a，内齿圈固定，行星轮绕各自中心绝对转角 −2a，中心公转 a。',
        'solid_check':{p['id']:{'valid':p['shape'].isValid(),'faces':len(p['shape'].Faces()),
                                'volume_mm3':p['shape'].Volume()} for p in parts},
        'initial':initial,
        'planet_pair_clearance_by_tip_envelope_mm':adjacent,
        'analysis':'以行星架为参照系，逐帧求 OCCT 实体完整端面间最小距离。等截面直齿沿 X 同宽。三副啮合相隔 120°，齿数均为 3 的倍数，先各查初相位，再以 PL1 覆盖一个重复周期。以两件外缘至最近采样点最大可能位移之和扣减抽样值，作连续间隙保守估计。结果受数值精度影响。',
        'period_output_deg':360./INT,'frames':count+1,'mesh_check':report,
        'test_rebuild':{'pitch_backlash_per_mesh_mm':.032,
                        'initial_SUN_PL_mm':delta[0],'initial_RING_PL_mm':delta[1]},
        'sample_columns':['output_deg','SUN_PL1_mm','RING_PL1_mm'],
        'samples':[[round(x,10) for x in row] for row in samples],
    }
    write(ROOT/'gear-check.json',result)
    return report


if __name__=='__main__':
    print(check())
