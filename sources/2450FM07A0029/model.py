"""3D model of a Johanson 0402 filter with 4 terminals (2450FM07A0029 datasheet, p. 1).

L 1.0, W 0.5, T 0.4 (maximum), end terminals a = 0.18, side terminals b = 0.25, mark on the side of terminal 1.
Run: <CadQuery python> -I model.py <out.step>. Origin at the body centre, z = 0 on the board.
"""
import sys
import cadquery as cq

L, W, T, A, B = 1.0, 0.5, 0.4, 0.18, 0.25
box = lambda x, y, z, w, h, t: cq.Workplane("XY", origin=(x, y, z)).rect(w, h).extrude(t)
ends = [box(s * (L - A) / 2, 0, 0, A, W, T) for s in (-1, 1)]
sides = [box(0, s * (W / 2 - 0.04), 0, B, 0.08, T) for s in (-1, 1)]
body = box(0, 0, 0.01, L - 2 * A, W - 0.02, T - 0.02)
for s in sides:
    body = body.cut(s)
mark = box(-0.19, 0, T - 0.01, 0.24, 0.2, 0.01)
asm = cq.Assembly(name="filter")
asm.add(body, name="body", color=cq.Color(0.85, 0.85, 0.80, 1))
for i, m in enumerate(ends + sides):
    asm.add(m, name=f"terminal{i}", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.add(mark, name="mark", color=cq.Color(0.45, 0.05, 0.05, 1))
asm.save(sys.argv[1], "STEP")
