"""Independent readback of nominal J1. Python -B src/review.py, CadQuery and ezdxf.
No design-generation module is imported. This check does not replace or regenerate the original review.
"""
import cadquery as cq, ezdxf
from pathlib import Path
from itertools import combinations
from collections import Counter
from math import sqrt, pi, cos, sin, radians
from hashlib import sha256
import csv,json,re
p=Path(__file__).resolve().parents[1]
def data(k):return json.loads((p/k).read_text())
def step(k):return cq.importers.importStep(str(p/k)).solids().vals()
def assembly(k):
    ids=re.findall(r" = PRODUCT\('([^']+)'",(p/k).read_text())[1:]
    bodies=step(k)
    assert len(set(ids))==len(ids)==len(bodies)
    assert all(x.isValid() and x.Volume()>0 for x in bodies)
    return dict(zip(ids,bodies))
def cylinders(s,r,axis=0):
    result=[]
    for f in s.Faces():
        if f.geomType()!='CYLINDER':continue
        g=f._geomAdaptor().Cylinder()
        if abs(g.Radius()-r)>1e-6 or abs(g.Axis().Direction().Coord()[axis])<.99999:continue
        b=f.BoundingBox()
        x,y,z=g.Location().Coord()
        result.append(tuple(round(v,5) for v in ((y,z,b.xmin,b.xmax) if axis==0 else (x,y,b.zmin,b.zmax))))
    return sorted(result)
def readback():
    a=assembly('DH16-J1.step')
    m=assembly('J1-module.step')
    rows=list(csv.reader((p/'BOM.csv').open(encoding='utf-8-sig')))[1:]
    motions={r[0]:r[3] for r in rows}
    assert list(a)==list(motions)==[r['id'] for r in data('parts.json')]
    assert list(a)[:51]==list(m) and len(a)==len(rows)==92
    assert all(abs(a[i].Volume()-s.Volume())<1e-6 and (a[i].Center()-s.Center()).Length<1e-6 for i,s in m.items())
    src={r['id']:r for r in data('ref/kinematics.json')['parts']}
    assert src['I1']['offset']==[33,86,0] and src['I2']['offset']==[0,39,0]
    palm=[q for q in cylinders(step('ref/P00.step')[0],1.6) if q[2]>21]
    print('Palm',palm,flush=True)
    assert len(palm)==2 and sum(b+c for _,__,b,c in palm)/4==33 and all(q[:2]==(86.,0.) for q in palm)
    assert [v for v in cylinders(step('ref/F39.step')[0],1.6) if v[0]==39]==cylinders(a['IF3'],1.6)
    assert cylinders(a['I2p'],1.5)[0][:2]==(39.,0.)
    assert cylinders(a['SHAFT'],1)[0][:2]==(0.,0.)
    assert cylinders(a['CAP'],9)==[(0.,0.,-9.5,-7.95)]
    assert cylinders(a['FLANGE'],7.5)==[(0.,0.,7.65,9.5)]
    pattern=[(6.,0.),(-3.,round(3*sqrt(3),5)),(-3.,-round(3*sqrt(3),5))]
    for sg,cap,ear,tag in [(-1,'CAP','FIXEAR','K'),(1,'FLANGE','IF3','U')]:
        for part,r,x1,x2 in [(cap,.7,8.3,9.5),(ear,.8,9.5,12)]:
            assert cylinders(a[part],r)==sorted((y,z,*sorted((x1*sg,x2*sg))) for y,z in pattern)
        for n,(y,z) in enumerate(pattern,1):
            pin=tag+str(n)
            assert cylinders(a[pin],.675)==[(y,z,*sorted((8.45*sg,12*sg)))]
            assert a[cap].isInside((sg*8.25,y,z)) and not a[cap].isInside((sg*8.35,y,z))
            assert a[pin].distance(a[ear])<1e-6 and abs(a[pin].distance(a[cap])-.025)<1e-6
    for i,y in enumerate((-16,-21),1):
        assert cylinders(a['Z'+str(i)],1.09,2)==[(-9,y,-9,9)]
        for k in ['P3','FIXEAR']:assert any(v[:2]==(-9,y) for v in cylinders(a[k],1.1,2))
    print('Holes OK',flush=True)
    d=ezdxf.readfile(p/'J1-interface.dxf')
    audit=d.audit()
    assert not audit.errors and not audit.fixes and d.units==4 and d.dxfversion=='AC1032'
    ms=d.modelspace()
    ds=[round(v.get_measurement(),6) for v in ms.query('DIMENSION')]
    assert sorted(ds)==[2.5,2.5,12,12,15,18,18,19,24] and d.dimstyles.get('J1MM').dxf.dimlfac==1
    for k,sg in [('FIX',-1),('OUT',1)]:
        centers=[(round(sg*c.dxf.center.x-27.6,5),round(c.dxf.center.y,5)) for c in ms.query('CIRCLE') if c.dxf.layer==k and abs(c.dxf.radius-.7)<1e-6]
        assert sorted(centers)==sorted(pattern)
    report=data('stack-check.json')
    boxes={i:s.BoundingBox() for i,s in a.items()}
    pairs={(u,v) for u,v in combinations(a,2) if not boxes[u].isOut(boxes[v])} if hasattr(boxes['CAP'],'isOut') else {(u,v) for u,v in combinations(a,2) if all(getattr(boxes[i],axis+'min')<=getattr(boxes[j],axis+'max')+1e-6 for axis in 'xyz' for i,j in [(u,v),(v,u)])}
    print('Static candidates',len(pairs),flush=True)
    assert pairs=={(u,v) for u,v,vol in report['boolean_results'] if vol<=1e-6}
    for u,v in sorted(pairs):
        common=a[u].intersect(a[v])
        assert common.isValid() and sum(abs(s.Volume()) for s in common.Solids())<1e-6,(u,v)
    print('Static complete',flush=True)
    return a,report,motions,ms,ds
if __name__=='__main__':
    a,report,motions,ms,ds=readback()
    gaps={k:round(a[i].distance(a[j]),8) for k in [*report['selected_gap_mm'],'SEAT/FLANGE'] for i,j in [k.split('/')]}
    assert all(abs(gaps[k]-v)<1e-6 for k,v in report['selected_gap_mm'].items())
    assert abs(gaps['SEAT/FLANGE']-.12)<1e-6
    assert len(a['SUN'].Faces())==111 and len(a['RING'].Faces())==219
    for key,n in [('SUN',18),('RING',54),('PL1',18),('PL2',18),('PL3',18)]:
        end=[f for f in a[key].Faces() if abs(f.Center().x-1)<1e-6]
        assert len(end)==1 and len(end[0].Edges())==(4 if key=="RING" else 6)*n+1
    for k in ['PL1','PL2','PL3']:
        assert cylinders(a[k],.72)[0][:2]==cylinders(a['PIN'+k[-1]],.7)[0][:2]
    sampled={}
    for angle in [0,17.5,37.5,62.5,75]:
        piece=a['IF3'].rotate((0,0,0),(1,0,0),angle)
        sampled[angle]=[round(piece.distance(a[k]),6) for k in ('P3','SHELL')]
    print(gaps,sampled,flush=True)
    import zipfile,xml.etree.ElementTree as ET
    with zipfile.ZipFile(p/'J1-robot.zip') as z:
        assert not z.testzip()
        root=ET.fromstring(z.read('J1.urdf'))
        assert {l.get('name') for l in root.findall('link')}==set(a)
        assert all(v.get('filename') in z.namelist() for v in root.findall('.//mesh'))
        j={v.attrib['name']:v for v in root.findall('joint')}
        assert len(j)==91 and j['J_IF3'].find('axis').get('xyz')=='1 0 0'
        for key,v in [('J_SHAFT',4),('J_PL1',-3),('J_PL2',-3),('J_PL3',-3)]:
            mimic=j[key].find('mimic')
            assert mimic.get('joint')=='J_IF3' and float(mimic.get('multiplier'))==v
        assert abs(float(j['J_IF3'].find('limit').get('upper'))-radians(75))<1.e-8
    # Re-running geometry checks cannot confer the first reviewer’s approval on new files.
    old=data('review.json')['sha256'] if (p/'review.json').is_file() else {}
    changed=[k for k,d in old.items() if not (p/k).is_file() or sha256((p/k).read_bytes()).hexdigest()!=d]
    print(json.dumps(dict(nominal_readback_complete=True,independent_review_matches=bool(old) and not changed,changed=changed),ensure_ascii=False))
