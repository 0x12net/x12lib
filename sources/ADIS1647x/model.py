"""3D model of Analog Devices ADIS1647x (ML-44-1): python model.py <out.step>
Datasheet ADIS16475 Rev. D p. 37: body 11 x 15, overall height 11.0, ball pitch 1.27, ball 0.75,
gap 0.9 max; p. 32: substrate 1.57 thick. Assumed: gap 0.6 (reflowed ball), lid inset 0.15, pin 1 ring."""
import sys
import cadquery as cq

L, W, H, GAP, SUB, P, D = 11.0, 15.0, 11.0, 0.6, 1.57, 1.27, 0.75
ROWS = ["12345678", "3456", "2367", "36", "2367", "1368", "2367", "1368", "234567", "1368"]   # A B C D E F G H J K

sub = cq.Workplane("XY").workplane(offset=GAP).rect(L, W).extrude(SUB).edges("|Z").fillet(0.4)
lid = (cq.Workplane("XY").workplane(offset=GAP + SUB).rect(L - 0.3, W - 0.3).extrude(H - GAP - SUB)
       .edges("|Z").fillet(0.4).faces(">Z").edges().fillet(0.2))
xy = [(-L / 2 + 1.45, W / 2 - 1.45)]
hole = cq.Workplane("XY").workplane(offset=H - 0.3).pushPoints(xy).circle(0.35).extrude(1)
ring = cq.Workplane("XY").workplane(offset=H - 0.02).pushPoints(xy).circle(0.6).circle(0.48).extrude(0.03)
lid = lid.cut(hole)
pts = [((int(c) - 4.5) * P, (4.5 - r) * P) for r, row in enumerate(ROWS) for c in row]
ball = cq.Workplane("XY").sphere(D / 2).translate((0, 0, D / 2 - 0.05))
cutoff = cq.Workplane("XY").box(2, 2, GAP, centered=(True, True, False))
ball = ball.intersect(cutoff).val()
balls = cq.Compound.makeCompound([ball.translate(cq.Vector(x, y, 0)) for x, y in pts])
asm = cq.Assembly(name="ADIS1647x")
asm.add(sub, name="substrate", color=cq.Color(0.10, 0.30, 0.15, 1))
asm.add(lid, name="lid", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(ring, name="mark", color=cq.Color(0.9, 0.9, 0.9, 1))
asm.add(balls, name="balls", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
