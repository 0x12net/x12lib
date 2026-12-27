"""MTS-1xx-A2 toggle switch, datasheet ES102 p. 2: body 13.2 x 7.9 x 9.5, bushing M6 8.8 high, lever 11, 24 deg,
terminals 0.8 x 1.2 x 6.3 at 4.7 mm. Nuts, washer and the metal frame are scaled from the drawing.
python model.py OUT.step   (CadQuery)"""
import sys
import cadquery as cq

L, W, H, BUSH, LEVER, P = 13.2, 7.9, 9.5, 8.8, 11.0, 4.7
base = cq.Workplane("XY").box(L - 0.6, W - 0.4, H - 1, centered=(True, True, False))
frame = (cq.Workplane("XY").box(L, W, H - 3, centered=(True, True, False)).translate((0, 0, 3)))
legs = cq.Workplane("XY").pushPoints([(-(L - 1.4) / 2, 0), ((L - 1.4) / 2, 0)]).rect(1.4, W).extrude(3)
frame = frame.union(legs).cut(base)
top = lambda z: cq.Workplane("XY").workplane(offset=H + z)
steel = frame.union(top(0).circle(3).extrude(BUSH)).union(top(0).polygon(6, 9).extrude(1.6))
steel = steel.union(top(1.7).circle(6).extrude(0.8)).union(top(3).polygon(6, 9).extrude(1.6))
steel = steel.cut(top(BUSH - 2).circle(2).extrude(2))
lever = (cq.Workplane("XY").circle(1.1).workplane(offset=LEVER + 1).circle(1.5).loft()
         .union(cq.Workplane("XY").sphere(1.5).translate((0, 0, LEVER + 1)))
         .rotate((0, 0, 0), (0, 1, 0), -12).translate((0, 0, H + BUSH - 2)))
pins = cq.Workplane("XY").workplane(offset=-6.3).pushPoints([(-P, 0), (0, 0), (P, 0)]).rect(0.8, 1.2).extrude(6.3)
asm = cq.Assembly(name="SW_Toggle_SPDT_MTS-1xx-A2_P4.70mm_Vertical")
asm.add(base, name="base", color=cq.Color(0.70, 0.10, 0.10, 1))
asm.add(steel, name="steel", color=cq.Color(0.80, 0.80, 0.80, 1))
asm.add(lever, name="lever", color=cq.Color(0.86, 0.86, 0.86, 1))
asm.add(pins, name="pins", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
