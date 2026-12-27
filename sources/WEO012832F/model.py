"""3D model of the 0.91 in 128x32 OLED panel, FPC folded under the glass.

Winstar WEO012832F drawing (p. 3): glass 30 x 11.5, cap glass 26.6 long, polarizer 25.6 x 10.5, active area
22.384 x 5.584 at 2.1/2.1 from the corner, thickness 1.26 (0.55 + 0.5 + polarizer), FPC 9 wide, 10.5 long,
0.1 thick, contacts 2 x 0.32, pitch 0.62. Not from the drawing: the fold, and the 0.25 mm below the glass
(FPC and adhesive tape).
Run: <CadQuery python> -I model.py <out.step>. Origin at the glass centre, z = 0 on the board.
"""
import sys
import cadquery as cq

GAP, X, Y = 0.25, 15.0, 5.75
box = lambda x0, x1, y0, y1, z0, z1: cq.Workplane("XY", origin=((x0 + x1) / 2, (y0 + y1) / 2, z0)).rect(x1 - x0, y1 - y0).extrude(z1 - z0)

rear = box(-X, X, -Y, Y, GAP, GAP + 0.55)
cap = box(-X, -X + 26.6, -Y, Y, GAP + 0.55, GAP + 1.05)
pol = box(-X + 0.5, -X + 26.1, -Y + 0.5, Y - 0.5, GAP + 1.05, GAP + 1.26)
aa = box(-X + 2.1, -X + 24.484, Y - 2.1 - 5.584, Y - 2.1, GAP + 1.26, GAP + 1.27)
t, cy = 0.1, -1.15
z0, z1 = 0.03, GAP + 0.55                      # undersides of the lower and the upper run of the FPC
r = (z1 + t - z0) / 2                          # outer radius of the fold
end = X - 1.75                                 # free end: contacts centred 0.75 mm inside the glass edge
xb = X + (10.5 - 1.75 - 3.1416 * (r - t / 2)) / 2   # FPC length 10.5 mm beyond the glass
fpc = (cq.Workplane("XZ", origin=(0, cy + 4.5, 0)).moveTo(end, z0).lineTo(xb, z0)
       .threePointArc((xb + r, z0 + r), (xb, z1 + t)).lineTo(-X + 27.6, z1 + t).lineTo(-X + 27.6, z1).lineTo(xb, z1)
       .threePointArc((xb + r - t, z0 + r), (xb, z0 + t)).lineTo(end, z0 + t).close().extrude(9.0))
pins = [box(end, end + 2, -5.18 + 0.62 * i - 0.16, -5.18 + 0.62 * i + 0.16, 0, z0) for i in range(14)]
asm = cq.Assembly(name="OLED")
glass = cq.Color(0.55, 0.62, 0.65, 0.6)
asm.add(rear, name="glass_rear", color=glass)
asm.add(cap, name="glass_cap", color=glass)
asm.add(pol, name="polarizer", color=cq.Color(0.06, 0.06, 0.08, 1))
asm.add(aa, name="active_area", color=cq.Color(0.15, 0.2, 0.35, 1))
asm.add(fpc, name="fpc", color=cq.Color(0.80, 0.50, 0.12, 1))
asm.add(cq.Workplane(cq.Compound.makeCompound([p.val() for p in pins])), name="contacts", color=cq.Color(0.85, 0.68, 0.30, 1))
asm.save(sys.argv[1], "STEP")
