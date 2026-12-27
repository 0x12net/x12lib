"""Bourns CSS2H-3920, datasheet p. 2, variant R-L500 (H 1.29 max, Y 0.76 max). ALLOY is scaled from the drawing.
python model.py OUT.step   (CadQuery)"""
import sys
import cadquery as cq

L, W, T, H = 10.0, 5.2, 0.76, 1.2      # length, width, terminal thickness, overall height
FOOT, ALLOY = 1.2, 5.0        # length of one foot on the board, length of the resistive strip

r = H - T                            # rise of the middle over the feet
a, f = ALLOY / 2, L / 2 - FOOT
foot = [(-L / 2, 0), (-f, 0), (-a, r), (-a, H), (-f, T), (-L / 2, T)]
cu = cq.Workplane("XZ").polyline(foot).close().extrude(W / 2, both=True)
cu = cu.union(cu.mirror("YZ"))
strip = cq.Workplane("XY").box(ALLOY, W, T, centered=(True, True, False)).translate((0, 0, r))
asm = cq.Assembly(name="R_Shunt_Bourns_CSS2H-3920_10052Metric")
asm.add(cu, name="terminals", color=cq.Color(*(0.8, 0.5, 0.32), 1))
asm.add(strip, name="strip", color=cq.Color(*(0.45, 0.45, 0.45), 1))
asm.save(sys.argv[1], "STEP")
