"""3D model of WJ25C-B-7.62-06P from the EasyEDA STEP of C14864.

Three of the six screws in that file are broken solids (inside out, 10 mm wide); they are replaced by
copies of the three good ones, moved by three pitches. The legs, one solid with the housing, are cut off at the board surface to colour them.
Usage: python -I model.py C14864.step <out>.step
"""
import sys

import cadquery as cq

PITCH = 7.62
solids = cq.importers.importStep(sys.argv[1]).solids().vals()
good = [s for s in solids if s.Volume() > 0]
body = max(good, key=lambda s: s.Volume())
screws = [s for s in good if 38 < s.Volume() < 40]          # heads, on poles 4 to 6
plates = [s for s in good if 34 < s.Volume() < 36]          # wire clamps, on all poles
assert len(screws) == 3 and len(plates) == 6
screws += [s.translate(cq.Vector(-3 * PITCH, 0, 0)) for s in screws]
below = cq.Solid.makeBox(60, 30, 10, cq.Vector(-30, -15, -10))
legs = body.intersect(below).Solids()
assert len(legs) == 6
asm = cq.Assembly()
asm.add(cq.Workplane(obj=body.cut(below)), color=cq.Color(0.15, 0.15, 0.15, 1))
for s in screws + plates + legs:
    asm.add(cq.Workplane(obj=s), color=cq.Color(0.82, 0.82, 0.82, 1))
asm.export(sys.argv[2], "STEP") if hasattr(asm, "export") else asm.save(sys.argv[2], "STEP")
