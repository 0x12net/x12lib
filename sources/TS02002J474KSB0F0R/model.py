"""Suntan TS02 0.47 uF 630 V: L 24, T 11, H 17 max, P 20, lead 0.8, coating on the leads 1.5 max (datasheet p. 1).
python model.py OUT.step   (CadQuery)"""
import sys
import cadquery as cq

L, T, H, P, D, STAND, TAIL = 24.0, 11.0, 17.0, 20.0, 0.8, 1.5, 3.0
body = (cq.Workplane("XY").box(L, T, H, centered=(True, True, False)).translate((0, 0, STAND))
        .edges("|Y").fillet(3.0).edges("#Y").fillet(3.0))
leads = cq.Workplane("XY").workplane(offset=-TAIL).pushPoints([(-P / 2, 0), (P / 2, 0)]).circle(D / 2).extrude(TAIL + STAND + 4)
asm = cq.Assembly(name="C_Rect_L24.0mm_W11.0mm_P20.00mm_Suntan_TS02")
asm.add(body, name="body", color=cq.Color(0.55, 0.16, 0.10, 1))
asm.add(leads.cut(body), name="leads", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
