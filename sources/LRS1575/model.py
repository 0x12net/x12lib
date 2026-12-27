"""LRS1575 shunt. L, W, ALLOY, T: TE TLRS1575 datasheet p. 2 (0.5 mm copper); FOOT, H: Milliohm HoLRS1575-0.7mR p. 3.
python model.py OUT.step   (CadQuery)"""
import sys
import cadquery as cq

L, W, T, H = 15.2, 7.5, 0.5, 0.9      # length, width, terminal thickness, overall height
FOOT, ALLOY = 4.2, 5.0        # length of one foot on the board, length of the resistive strip

r = H - T                            # rise of the middle over the feet
a, f = ALLOY / 2, L / 2 - FOOT
foot = [(-L / 2, 0), (-f, 0), (-a, r), (-a, H), (-f, T), (-L / 2, T)]
cu = cq.Workplane("XZ").polyline(foot).close().extrude(W / 2, both=True)
cu = cu.union(cu.mirror("YZ"))
strip = cq.Workplane("XY").box(ALLOY, W, T, centered=(True, True, False)).translate((0, 0, r))
asm = cq.Assembly(name="R_Shunt_LRS1575_15.2x7.5mm")
asm.add(cu, name="terminals", color=cq.Color(*(0.8, 0.5, 0.32), 1))
asm.add(strip, name="strip", color=cq.Color(*(0.45, 0.45, 0.45), 1))
asm.save(sys.argv[1], "STEP")
