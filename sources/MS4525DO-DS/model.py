"""3D model of TE MS4525DO-DSvoixxxyP: python model.py <out.step>
Datasheet 07/2023 p. 11: substrate 12.4 x 9.9, covers 7.2 high together, ports 7.5 long, d 2.1 / 3.5,
4.3 apart across and 3.6 in height; leads 0.5 x 0.3, pitch 2.5, rows 12.7, shoulder 4.9 below the substrate,
tip 7.6. Scaled off the drawing: covers 8.4 x 9.5, substrate 1.07 thick, shoulder 1.5 wide, cover bottom 1.8 above the board."""
import sys
import cadquery as cq

ZS, TS = 4.9, 1.07                 # substrate bottom above the board, thickness
Z0, Z1 = 1.8, 9.0                  # covers, bottom and top
PY = [3.81, 1.27, -1.27, -3.81]

sub = cq.Workplane("XY").workplane(offset=ZS).rect(12.4, 9.9).extrude(TS)
top = cq.Workplane("XY").workplane(offset=ZS + TS).rect(8.4, 9.5).extrude(Z1 - ZS - TS).edges("|Z or >Z").fillet(0.3)
bot = cq.Workplane("XY").workplane(offset=Z0).rect(8.4, 9.5).extrude(ZS - Z0).edges("|Z or <Z").fillet(0.3)

def port(x, z):
    r = [(0.4, 0), (1.25, 0), (1.05, 1.3), (1.05, 3.5), (1.75, 3.5), (1.05, 6.5), (1.05, 7.5), (0.4, 7.5)]
    p = cq.Workplane("XY").polyline(r).close().revolve(360, (0, 0, 0), (0, 1, 0))
    root = cq.Workplane("XZ").center(x, z).circle(1.25).extrude(0.4).translate((0, 4.95, 0))
    return p.translate((x, 4.95, z)).union(root)

top = top.union(port(2.15, 7.2))
bot = bot.union(port(-2.15, 3.6))

def lead(s, y):
    x = 6.35 * s
    v = cq.Workplane("XY").box(0.3, 1.5, 6.6, centered=(True, True, False)).translate((x, y, 0))
    tip = cq.Workplane("XY").box(0.3, 0.5, 2.7, centered=(True, True, False)).translate((x, y, -2.7))
    clip = cq.Workplane("XY").box(1.7, 1.5, 0.25, centered=(True, True, False))
    c = clip.translate((s * 5.65, y, ZS + TS)).union(clip.translate((s * 5.65, y, ZS - 0.25)))
    return v.union(tip).union(c)

leads = None
for s in (-1, 1):
    for y in PY:
        leads = lead(s, y) if leads is None else leads.union(lead(s, y))
leads = leads.cut(sub)
asm = cq.Assembly(name="MS4525DO-DS")
asm.add(sub, name="substrate", color=cq.Color(0.90, 0.89, 0.84, 1))
asm.add(top, name="cover_top", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(bot, name="cover_bottom", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(leads, name="leads", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
