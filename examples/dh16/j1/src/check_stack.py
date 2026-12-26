"""Check the assembled, unrotated DH16 + J1 B-reps without meshing.
Run from the project root with python -B src/check_stack.py.
"""
from itertools import combinations
from math import sqrt
from common import ROOT,read,write
import joint
import mount

VOLUME_TOL=1e-6
LENGTH_TOL=1e-6

def bounds_gap(a,b):
    return sqrt(sum(max(0,getattr(a,u+'min')-getattr(b,u+'max'),
                        getattr(b,u+'min')-getattr(a,u+'max'))**2 for u in 'xyz'))

def geometry(cfg):
    spec=cfg['interfaces']
    mount.PCD=spec['pcd']
    mount.EAR_HOLE=spec['ear_bore']
    mount.SHANK=spec['pin_diameter']
    mount.BITE=spec['engagement']
    hardware=joint.build(cfg)
    fixtures=mount.build()
    return hardware,fixtures

def check():
    cfg=read(ROOT/'parameters.json')
    hardware,fixtures=geometry(cfg)
    shapes={p['id']:p['shape'] for p in hardware+fixtures}
    module={p['id'] for p in hardware}
    assert len(shapes)==len(hardware)+len(fixtures)
    bounds={k:s.BoundingBox() for k,s in shapes.items()}
    tests={key:dict(total=0,excluded_by_aabb=0,boolean_common=0)
           for key in ['mount','mixed','module']}
    errors=[]
    checked=[]
    for i,j in combinations(shapes,2):
        kind=['mount','mixed','module'][int(i in module)+int(j in module)]
        tests[kind]['total']+=1
        if bounds_gap(bounds[i],bounds[j])>LENGTH_TOL:
            tests[kind]['excluded_by_aabb']+=1
            continue
        common=shapes[i].intersect(shapes[j])
        if not common.isValid():raise RuntimeError(('invalid Boolean result',i,j))
        volume=sum(abs(s.Volume()) for s in common.Solids())
        tests[kind]['boolean_common']+=1
        checked.append([i,j,round(volume,10)])
        if volume>VOLUME_TOL:
            errors.append(checked[-1])
            print('Interference',errors[-1],flush=True)
    n=len(shapes)
    assert sum(d['total'] for d in tests.values())==n*(n-1)//2
    assert all(d['total']==d['excluded_by_aabb']+d['boolean_common'] for d in tests.values())
    gaps={}
    for a,b in [('PM1','STATOR'),('PM1','W1'),('W1','STATOR'),('W1','W2'),
                ('HUB','STATOR'),('J1','J1I'),('J2','J2I'),('MAG','ENC'),
                ('SHELL','FLANGE'),('SHELL','IF3'),('BRGO','BRGI'),
                ('FLANGE','U1'),('CAP','K1'),('PL1','PIN1'),('IF3','P3'),
                ('FIXEAR','P3'),('Z1','P3'),('Z1','FIXEAR')]:
        gaps[a+'/'+b]=round(shapes[a].distance(shapes[b]),8)
    report={
        'scope':'静态零位。手指取 R1 张开姿态，含 3 个行星轮及所有紧固件，按零件编号逐对检查。未验证动态载荷、实物公差与工艺。',
        'method':'轴对齐包围盒净距大于 1e−6 mm 的组合排除，余者逐对 OCC 布尔求交并累加相交实体绝对体积。无对称省略。',
        'parameters':cfg,
        'parts':{'module':len(hardware),'mount':len(fixtures),'total':n},
        'pairs':n*(n-1)//2,
        'counts':tests,
        'checked_boolean_pairs':len(checked),
        'selected_gap_mm':gaps,
        'volume_tolerance_mm3':VOLUME_TOL,
        'interferences':errors,
        'boolean_columns':['first','second','volume_mm3'],
        'boolean_results':checked,
    }
    write(ROOT/'stack-check.json',report)
    print({k:report[k] for k in ('parts','pairs','counts','selected_gap_mm','interferences')})
    if errors:raise RuntimeError('Positive-volume intersections exceed tolerance')

if __name__=='__main__':check()
