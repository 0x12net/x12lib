"""BH-18650-B1BA002: the model of the old library (18650-smd.step, IN) without the two 3.4 mm pegs that this
variant does not have, the third peg cut to 1.6 mm (datasheet drawing).
python model.py IN.step OUT.step   (CadQuery)"""
import sys
import cadquery as cq

minus, body, plus = cq.importers.importStep(sys.argv[1]).solids().vals()      # +y up, cell along z
box = lambda x, y, z: cq.Solid.makeBox(x[1] - x[0], y[1] - y[0], z[1] - z[0], cq.Vector(x[0], y[0], z[0]))
for x, z in (((-11, -5), (-32, -23)), ((5, 11), (23, 32))):
    body = body.cut(box(x, (-4, 0), z))
body = body.cut(box((-11, 11), (-4, -1.6), (-40, 40)))
asm = cq.Assembly(name="BatteryHolder_MYOUNG_BH-18650-B1BA002_1x18650")
asm.add(cq.Workplane(body), name="body", color=cq.Color(0.12, 0.12, 0.12, 1))
asm.add(cq.Workplane(minus), name="minus", color=cq.Color(0.85, 0.68, 0.30, 1))
asm.add(cq.Workplane(plus), name="plus", color=cq.Color(0.85, 0.68, 0.30, 1))
asm.save(sys.argv[2], "STEP")
