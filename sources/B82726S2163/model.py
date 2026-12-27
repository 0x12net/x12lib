"""3D model of TDK/EPCOS B82726S2163: python model.py <out.step>
Datasheet 07/2012 p. 3: 50 max wide, 49 max high, base plate 38 x 23, wires d 1.6, 4 below the board,
18 x 16.5 between them. Assumed (not in the drawing): core and winding sizes, wire paths, base plate 3 thick."""
import sys
import cadquery as cq

R, ZC = 24.5, 24.5                  # ring with winding: outer radius, centre height
core = cq.Workplane("XZ").center(0, ZC).circle(R - 2.2).circle(11.5).extrude(6.0, both=True)
turns = []
for side in (0, 180):
    for i in range(11):
        a = side - 55 + i * 11
        turn = cq.Workplane("XZ").rect(R - 9.0, 1.6).extrude(7.5, both=True)
        inner = cq.Workplane("XZ").rect(R - 9.0 - 3.2, 5).extrude(5.9, both=True)
        t = turn.cut(inner).translate(((R + 9.0) / 2, 0, 0)).rotate((0, 0, 0), (0, 1, 0), -a).translate((0, 0, ZC))
        turns.append(t.val())
base = cq.Workplane("XY").rect(38, 23).extrude(3).edges("|Z").fillet(1)
post = cq.Workplane("XY").rect(5, 9).extrude(14)                # snap-in holder in the gap of the winding
clip = cq.Workplane("XY").workplane(offset=ZC + 9.5).rect(5, 13).extrude(14.2)
holder = post.union(clip).cut(core)
pins = (cq.Workplane("XY").workplane(offset=-4).pushPoints([(x, y) for x in (-9, 9) for y in (-8.25, 8.25)])
        .circle(0.8).extrude(9))
base = base.cut(pins)
asm = cq.Assembly(name="B82726S2163")
asm.add(core, name="core", color=cq.Color(0.25, 0.25, 0.27, 1))
asm.add(cq.Compound.makeCompound(turns), name="winding", color=cq.Color(0.72, 0.40, 0.18, 1))
asm.add(base, name="base", color=cq.Color(0.12, 0.12, 0.12, 1))
asm.add(holder, name="holder", color=cq.Color(0.12, 0.12, 0.12, 1))
asm.add(pins, name="pins", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
