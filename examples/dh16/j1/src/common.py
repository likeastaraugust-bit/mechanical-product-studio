"""All modelling uses mm and +X, relative to the original index MCP axis."""
from pathlib import Path
import json
import cadquery as cq
from math import sin,cos,radians
ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'ref'
ORIGIN=(0.,0.,0.)
X=(1.,0.,0.)
def rx(s,a):return s.rotate(ORIGIN,X,a) if a else s
def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,(x0,y0,z0))
def xc(r,a,b,y=0,z=0):
    return cq.Solid.makeCylinder(r,b-a,(a,y,z),X)
def ring(ro,ri,a,b,y=0,z=0):
    return xc(ro,a,b,y,z).cut(xc(ri,a-.2,b+.2,y,z))
def yz(r,a):
    return (r*cos(radians(a)),r*sin(radians(a)))
def part(id,name,s,color,group,motion='fixed',dx=0):
    bodies=s.Solids()
    if len(bodies)!=1 or not bodies[0].isValid() or bodies[0].Volume()<1.e-8:
        raise ValueError((id,len(bodies)))
    return dict(id=id,name=name,shape=bodies[0],color=color,group=group,motion=motion,dx=dx)
def source(code):return cq.importers.importStep(str(REF/(code+'.step'))).val()
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,indent=2,allow_nan=False)+'\n')
def read(path):return json.loads(path.read_text())

