"""3D models: PWD13F60 (ST DocID030865 Rev 2, p. 18-22) and onsemi UDFN14 case 517CN (esd8708-d.pdf, p. 9). Usage: script.py <out dir>"""
import sys, cadquery as cq
BLACK=cq.Color(.15,.15,.15,1); TIN=cq.Color(.82,.82,.82,1); MARK=cq.Color(.75,.75,.75,1)
def save(name,L,W,H,polys,t,dot,r):
    m=None
    for P in polys:
        s=cq.Workplane('XY').polyline(P).close().extrude(t); m=s if m is None else m.union(s)
    box=cq.Workplane('XY').box(L,W,H,centered=(True,True,False)); m=m.intersect(box)
    d=cq.Workplane('XY').workplane(offset=H-.02).center(*dot).circle(r).extrude(.02)
    body=box.cut(m).cut(d); a=cq.Assembly(); a.add(body,color=BLACK,name='body'); a.add(m,color=TIN,name='leads'); a.add(d,color=MARK,name='pin1'); a.save(f'{sys.argv[1]}/{name}.step','STEP')
def R(x0,x1,y0,y1): return [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
rot=lambda P:[(-x,-y) for x,y in P]
# package pads, top view, y up
A=[(-4.3,-3.63),(-3.52,-3.63),(-3.27,-2.63),(-.91,-2.63),(-.91,-4.93),(-1.68,-4.93),(-1.68,-6.23),(-4.3,-6.23)]   # GND
B=R(-4.75,-.53,2.85,6.25); C=[(-4.42,1.68),(-.21,1.68),(.93,1.09),(4.42,1.09),(4.42,-1.68),(.21,-1.68),(-.93,-1.09),(-4.42,-1.09)]
p=[A,rot(A),B,rot(B),C]
for y in(-2.4,-3.9,-4.55,-5.2,-5.85): p+=[R(-5,-4.6,y-.125,y+.125),R(4.6,5,-y-.125,-y+.125)]
q=R(-1.31,-.63,-6.5,-5.36); p+=[q,rot(q)]
for x in(-4.02,-1.68-.13): q=R(x-.13,x+.13,-6.5,-6.2); p+=[q,rot(q)]
for x in(-3.54,-.94): q=R(x-.15,x+.15,6.2,6.5); p+=[q,rot(q)]
for y in(5.6,3.0): q=R(-5,-4.7,y-.15,y+.15); p+=[q,rot(q)]
for y in(1.26,-.66): q=R(-5,-4.4,y-.15,y+.15); p+=[q,rot(q)]
save('ST_VFQFPN-28_10x13mm_PWD13F60',10,13,.85,p,.2,(-3.75,5.25),.3)
p=[]
for i in range(11):
    y=2.5-.5*i
    if i in(2,5,8): p+=[R(-.75,.75,y-.1,y+.1),[(-.45,y-.1),(-.3,y-.25),(.3,y-.25),(.45,y-.1),(.45,y+.1),(.3,y+.25),(-.3,y+.25),(-.45,y+.1)]]
    else: p.append(R(-.75,-.45,y-.1,y+.1))
save('OnSemi_UDFN-14_1.5x5.5mm_P0.5mm',1.5,5.5,.5,p,.13,(-.45,2.45),.12)
