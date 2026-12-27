"""TI DMQ0006A (VSON-HR-6, 1.5 x 1.5 mm), drawing 4222645/E, TPS62825 datasheet p. 32.
Run: python -I model.py <out>.step"""
import sys
import cadquery as cq

L = 1.5; H = 0.9; T = 0.2              # body side; height 0.8..1.0; lead thickness 0.2 typ
P = 0.5                                # pitch
AL, AW = 0.4, 0.25                     # leads 1-3: length 0.3..0.5, width 0.2..0.3
BL, BW = 0.8, 0.2                      # leads 4-6: length 0.7..0.9, width 0.15..0.25


def lead(x_edge, y, length, width, square=False):
    s = 1 if x_edge > 0 else -1
    w = cq.Workplane("XY").center(x_edge - s * length / 2, y).rect(length, width).extrude(T)
    return w if square else w.edges("|Z").edges("<X" if s > 0 else ">X").fillet(width / 2 - 0.001)


leads = [lead(-L / 2, P * (1 - i), AL, AW, i == 0) for i in range(3)]     # lead 1 has square corners
leads += [lead(L / 2, P * (i - 1), BL, BW) for i in range(3)]
body = cq.Workplane("XY").workplane(offset=0.01).rect(L, L).extrude(H - 0.01)
for p in leads:
    body = body.cut(p)
mark = cq.Workplane("XY").workplane(offset=H - 0.02).center(-0.5, 0.5).circle(0.12).extrude(0.02)
body = body.cut(mark)

asm = cq.Assembly(name="Texas_DMQ0006A_VSON-HR-6_1.5x1.5mm_P0.5mm")
asm.add(body, name="body", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(mark, name="mark", color=cq.Color(0.85, 0.85, 0.85, 1))
for i, p in enumerate(leads, 1):
    asm.add(p, name=f"pin{i}", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
