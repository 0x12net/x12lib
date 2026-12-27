"""3D model of TRACO TSRN 1-xxxxSM: python model.py <out.step>
Datasheet p. 4: body 15.2 x 9.3, height 7.6, standoff 0.3, leads 0.5 wide, span 11.8, foot 0.4.
Scaled off the same drawing: lead shoulder 1.0 wide, top of the lead at z = 1.25, lead thickness 0.25."""
import sys
import cadquery as cq

LX, LY, H, A1, SPAN = 9.3, 15.2, 7.6, 0.3, 11.8
PINS = [(-1, 5.08), (-1, -5.08), (1, -5.08), (1, -2.54), (1, 2.54), (1, 5.08)]   # 1 5 6 7 9 10
T, ZT = 0.25, 1.25

body = cq.Workplane("XY").workplane(offset=A1).rect(LX, LY).extrude(H - A1).edges("|Z").chamfer(0.2)
mark = cq.Workplane("XY").workplane(offset=H - 0.02).center(-3.5, 6.4).circle(0.5).extrude(0.03)
leads = None
for s, y in PINS:
    x0, x1, xf = LX / 2 - 0.3, LX / 2 + 0.65, SPAN / 2          # inside the body, outer bend, toe
    arm = cq.Workplane("XZ").polyline([(x0, ZT), (x1 + T, ZT), (x1 + T, T), (xf, T), (xf, 0), (x1, 0),
                                       (x1, ZT - T), (x0, ZT - T)]).close().extrude(0.25, both=True)
    wide = cq.Workplane("XY").box(x1 - x0, 1.0, T, centered=(False, True, False)).translate((x0, 0, ZT - T))
    arm = arm.union(wide)
    if s < 0:
        arm = arm.rotate((0, 0, 0), (0, 0, 1), 180)
    arm = arm.translate((0, y, 0))
    leads = arm if leads is None else leads.union(arm)
leads = leads.cut(body)
asm = cq.Assembly(name="TSRN1-xxxxSM")
asm.add(body, name="body", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(mark, name="mark", color=cq.Color(0.9, 0.9, 0.9, 1))
asm.add(leads, name="leads", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
