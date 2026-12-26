"""Drive packaging audit against the V1 geometry in sample/output.
Checks positive-volume B-rep intersections, not clearances under tolerance.
"""
from itertools import combinations
from pathlib import Path
import sys
import json
import numpy as np
import cadquery as cq
from drives import build, MOTOR, SIDES, ROWS, Z, SPOOL_X

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parents[1]/'.agents/skills/dexterous-hand-studio/scripts'))
from hand import forward, place


def check():
    source=ROOT/'sample/output'
    kernel=json.loads((source/'kinematics.json').read_text())
    rows=kernel['parts']
    samples=json.loads((source/'verification.json').read_text())['samples']
    ref={p.stem:cq.importers.importStep(str(p)).val() for p in (source/'parts').glob('*.step')}
    parts=build()
    summary=dict(variant='DH16 dorsal concept v2',candidate=MOTOR,
                 candidate_envelope_mm=[10,51],drive_instances=len(parts),
                 reference='sample/output/verification.json',pose_count=len(samples),
                 method='AABB rejection, then B-rep common volume. Tangency allowed.',
                 volume_threshold_mm3=0.0001,internal_pairs=0,frame_pairs=0,pose_pairs=0,
                 narrow_phase_count=0,interferences=[],
                 scope='Nominal cassette vs P00 and the original V1 motions. Excludes tendons, hardware tolerances, assembly paths, wiring and thermal duty.')
    def compare(a,b,key,pose=None):
        summary[key]+=1
        x,y=a['bounds'],b['bounds']
        if any(getattr(x,k+'max')<=getattr(y,k+'min')+1e-7 or getattr(y,k+'max')<=getattr(x,k+'min')+1e-7 for k in 'xyz'):
            return
        summary['narrow_phase_count']+=1
        v=a['shape'].intersect(b['shape']).Volume()
        if v>summary['volume_threshold_mm3']:
            record=dict(components=[a['id'],b['id']],common_volume_mm3=round(v,6),pose=pose)
            print(record,flush=True)
            summary['interferences'].append(record)
    for p in parts:p['bounds']=p['shape'].BoundingBox()
    for a,b in combinations(parts,2):compare(a,b,'internal_pairs')
    print('Cassette pairs checked',flush=True)
    for p in parts:compare(p,dict(id='P',shape=ref['P00'],bounds=ref['P00'].BoundingBox()),'frame_pairs')
    for i,s in enumerate(samples):
        q=[[0]*4]*5 if s['pose']=='zero' else [np.array(a)*s['fraction'] for a in kernel['poses'][s['pose']]]
        w=forward(rows,q)
        for r in rows[1:]:
            shape=place(ref[r['key']],w[r['id']])
            part=dict(id=r['id'],shape=shape,bounds=shape.BoundingBox())
            for p in parts: compare(p,part,'pose_pairs',i)
    # Ø1 probe through each outlet from the active barrel tangent towards the dorsal surface.
    summary['outlet_probe_diameter_mm']=1.0
    summary['outlet_pairs']=0
    for i,(side,y) in enumerate(zip(SIDES,ROWS),1):
        probe=cq.Solid.makeCylinder(.5,10,(side*SPOOL_X,y+4.5,Z),(0,0,-1))
        for p in parts:
            compare(p,dict(id=f'probe{i}',shape=probe,bounds=probe.BoundingBox()),'outlet_pairs')
    (ROOT/'v2/drive-check.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False)+'\n')
    if summary['interferences']:
        raise ValueError('Interference, see v2/drive-check.json')
    print('No positive-volume interference detected above threshold')


if __name__=='__main__':check()
