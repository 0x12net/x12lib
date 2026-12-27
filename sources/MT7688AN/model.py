# MT7688AN DR-QFN156 12 x 12 mm: CadQuery model. MediaTek MT7688 Datasheet v1.4, p. 43 to 46:
# D = E = 12.00, D1 = E1 = 11.75 (mould), A = 0.85, A1 = 0.02, A3 = 0.15 (lead frame), b = 0.22, L = 0.30,
# D2 = E2 = 5.80, corners cut at 45 deg (0.6 max), mould draft 5 to 15 deg (10 used).
# Frame: mm, z = 0 board, pin 1 at the top (+y) of the left side. Run: <venv>/bin/python -I model.py out.step
import sys, cadquery as cq
A, A1, A3, D, D1, B, L, EP = 0.85, 0.02, 0.15, 12.0, 11.75, 0.22, 0.30, 5.8
CH = 0.6
z0 = A1
base = cq.Workplane("XY").workplane(offset=z0).rect(D, D).extrude(A3).edges("|Z").chamfer(CH)
c, h = D1 / 2, D1 / 2 - CH
mould = (cq.Workplane("XY").workplane(offset=z0 + A3)
         .polyline([(-h, -c), (h, -c), (c, -h), (c, h), (h, c), (-h, c), (-c, h), (-c, -h)]).close()
         .extrude(A - z0 - A3, taper=10))
body = base.union(mould)
mark = cq.Workplane("XY").workplane(offset=A - 0.02).center(-4.6, 4.6).circle(0.4).extrude(0.02)
pins = cq.Workplane("XY").rect(EP, EP).extrude(A1 + 0.02)
for side in range(4):
    for i in range(39):
        c = D / 2 - L / 2 if i % 2 == 0 else D / 2 - L / 2 - 0.5
        p = (cq.Workplane("XY").rect(L, B).extrude(A3)
             .translate((-c, 4.75 - i * 0.25, 0)).rotate((0, 0, 0), (0, 0, 1), 90 * side))
        pins.add(p)
metal = cq.Workplane("XY").newObject([cq.Compound.makeCompound(pins.solids().vals())])
body = body.cut(mark)
body = body.cut(metal)
asm = cq.Assembly(name="MediaTek_DR-QFN-156-1EP_12x12mm_P0.5mm_EP5.8x5.8mm")
asm.add(body, name="body", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(metal, name="pins", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.add(mark, name="mark", color=cq.Color(0.6, 0.6, 0.6, 1))
asm.save(sys.argv[1], "STEP")
