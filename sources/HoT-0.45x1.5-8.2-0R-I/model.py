"""Milliohm HoT(0.45*1.5)-8.2-0R-I, datasheet p. 2: W 8.2, D 1.5, F 0.45, terminals A 0.8, insulation between them.
python model.py OUT.step   (CadQuery)"""
import sys
import cadquery as cq

L, W, T, A = 8.2, 1.5, 0.45, 0.8
C = 0.02                                       # insulating coat, thickness not in the datasheet
bar = cq.Workplane("XY").box(L, W - 2 * C, T - 2 * C, centered=(True, True, False)).translate((0, 0, C))
end = cq.Workplane("XY").box(A, W, T, centered=(True, True, False))
ends = end.translate((-(L - A) / 2, 0, 0)).union(end.translate(((L - A) / 2, 0, 0)))
coat = cq.Workplane("XY").box(L - 2 * A, W, T, centered=(True, True, False)).cut(bar)
asm = cq.Assembly(name="R_Jumper_Milliohm_HoT-8.2_8.2x1.5mm")
asm.add(bar.cut(ends).union(ends), name="metal", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.add(coat, name="coat", color=cq.Color(0.10, 0.10, 0.10, 1))
asm.save(sys.argv[1], "STEP")
