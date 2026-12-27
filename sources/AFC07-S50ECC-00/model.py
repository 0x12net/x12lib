# AFC07-S50E model from the checked 10-contact one: middle cell (2 contacts) repeated, latch 0.55 mm longer (DIM E 5.75 instead of 5.20).
# usage: model.py <10-contact .step> <out.step>
import sys,cadquery as cq
V=cq.Vector
big=sorted(cq.importers.importStep(sys.argv[1]).solids().vals(),key=lambda v:-v.Volume())[:4]
N=20                                        # extra 1 mm cells: 40 contacts
def slab(x0,x1,y0=-9,y1=9): return cq.Workplane("XY",origin=((x0+x1)/2,(y0+y1)/2,0)).box(x1-x0,y1-y0,20).val()
def stretch(s):
    c=s.intersect(slab(-.5,.5)); P=[s.intersect(slab(-30,-.5)).translate(V(-N/2,0,0)),s.intersect(slab(.5,30)).translate(V(N/2,0,0))]
    P+=[c.translate(V(i-N/2,0,0)) for i in range(N+1)]
    r=P[0]
    return r.fuse(*P[1:]).clean()
def longer(s,y,d):
    a=s.intersect(slab(-30,30,-9,y)).translate(V(0,-d,0)); b=s.intersect(slab(-30,30,y,9))
    f=[f for f in b.Faces() if abs(f.Center().y-y)<1e-4 and abs(f.normalAt().y)>.99]
    return b.fuse(a,*[cq.Solid.extrudeLinear(q,V(0,-d,0)) for q in f]).clean()
A=cq.Assembly()
col={'h':cq.Color(.93,.90,.82),'l':cq.Color(.12,.12,.12),'n':cq.Color(.8,.8,.8)}
h,l,n1,n2=big[0],big[1],big[2],big[3]
A.add(cq.Workplane(obj=stretch(h)),name='housing',color=col['h'])
A.add(cq.Workplane(obj=longer(stretch(l),-2.2,.55)),name='latch',color=col['l'])
for i,n in enumerate((n1,n2)):
    s=1 if n.Center().x>0 else -1; A.add(cq.Workplane(obj=n.translate(V(s*N/2,0,0))),name=f'nail{i}',color=col['n'])
A.export(sys.argv[2])
c=A.toCompound(); b=c.BoundingBox(); print(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax,[len(s.Solids()) for s in c.Shells()][:3],len(c.Solids()))
