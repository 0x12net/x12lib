"""FUET-9650B, datasheet p. 2: 9.6 x 9.6 x 5.0, terminals 1.5 wide, 1.7 long under the body, 0.2 thick; + at the left.
Side height of the terminals 2.4 and the cut corner 2.0 are scaled from the drawing.
python model.py OUT.step   (CadQuery)"""
import sys
import cadquery as cq

A, H, TW, TL, TT, SIDE, CUT, PORT = 9.6, 5.0, 1.5, 1.7, 0.2, 2.4, 2.0, 1.5
# cut corner next to the minus terminal: right, bottom in the top view with + at the left
h = A / 2
body = cq.Workplane("XY").workplane(offset=TT).polyline(
    [(-h, -h), (h - CUT, -h), (h, -h + CUT), (h, h), (-h, h)]).close().extrude(H - TT)
body = body.cut(cq.Workplane("XY").workplane(offset=H - 1).circle(PORT / 2).extrude(1))
bot = cq.Workplane("XY").box(TL, TW, TT, centered=(False, True, False)).translate((-h, 0, 0))
side = cq.Workplane("XY").box(TT, TW, SIDE, centered=(False, True, False)).translate((-h - 0.05, 0, 0))
pin = bot.union(side)
pins = pin.union(pin.mirror("YZ"))
asm = cq.Assembly(name="MagneticBuzzer_FUET-9650B_9.6x9.6mm")
asm.add(body.cut(pins), name="body", color=cq.Color(0.12, 0.12, 0.12, 1))
asm.add(pins, name="pins", color=cq.Color(0.85, 0.68, 0.30, 1))
asm.save(sys.argv[1], "STEP")
