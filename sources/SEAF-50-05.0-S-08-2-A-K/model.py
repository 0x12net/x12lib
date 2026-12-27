# Samtec SEAF-50 model made small: contacts and solder charges are instances of one extruded profile, taken from Samtec's STEP.
# usage: model.py <samtec.step> <out.step>
import sys,cadquery as cq
V=cq.Vector
S=sorted(cq.importers.importStep(sys.argv[1]).solids().vals(),key=lambda v:-v.Volume())
body,con,sol,mark=S
A=cq.Assembly(); blk=cq.Color(.1,.1,.1)
A.add(cq.Workplane(obj=body),name='body',color=blk); A.add(cq.Workplane(obj=mark),name='mark',color=blk)
X,Z=31.115,4.445
for nm,s,col in (('contact',con,cq.Color(.85,.68,.3)),('solder',sol,cq.Color(.75,.75,.78))):
    proto=[]
    for row in (0,1):                       # neighbouring rows are mirrored
        z=Z-1.27*row
        F=[f for f in s.Faces() if abs(f.BoundingBox().xmin-(X-.16))<.01 and abs(f.BoundingBox().xmax-(X-.16))<.01 and abs(f.Center().z-z)<.5]
        f=max(F,key=lambda f:f.Area())
        proto.append(cq.Workplane(obj=cq.Solid.extrudeLinear(f,V(.32,0,0)).translate(V(-X,0,-z))))
    print(nm,[p.val().Volume() for p in proto])
    for r in range(8):
        for c in range(50): A.add(proto[r%2],loc=cq.Location(V(X-1.27*c,0,Z-1.27*r)),name=f'{nm}_{"HGFEDCBA"[r]}{c+1}',color=col)
A.export(sys.argv[2],write_pcurves=False)
