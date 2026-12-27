"""3D model of Honeywell SSC/HSC, package SMT RN: python model.py <out.step>
Datasheet p. 22: 10.0 along the pins, 13.3 over the leads, covers 6.99 wide and 5.80 high together,
overall 6.77, leads 4.80 high, 0.46 wide, pitch 2.54; port d 1.93, 4.2 from the substrate edge at pins 5-8.
Scaled off the drawing: substrate 12.6 x 1.0, port 3.1 long, barb d 2.3, lead clip 1.7 wide."""
import sys
import cadquery as cq

H, HC = 6.77, 5.80
Z0 = H - HC                         # bottom of the lower cover above the board
ZS, TS = 3.3, 1.0                   # substrate
WS = 12.6
PY = [3.81, 1.27, -1.27, -3.81]

sub = cq.Workplane("XY").workplane(offset=ZS).rect(WS, 10.0).extrude(TS)
top = cq.Workplane("XY").workplane(offset=ZS + TS).rect(6.99, 9.6).extrude(H - ZS - TS).edges("|Z or >Z").fillet(0.4)
bot = cq.Workplane("XY").workplane(offset=Z0).rect(6.99, 9.6).extrude(ZS - Z0).edges("|Z or <Z").fillet(0.4)
r = [(0.35, 0), (0.965, 0), (0.965, 2.0), (1.15, 2.0), (1.15, 2.5), (0.85, 3.3), (0.35, 3.3)]
xp, zp = WS / 2 - 4.2, 5.5
port = cq.Workplane("XY").polyline(r).close().revolve(360, (0, 0, 0), (0, 1, 0)).translate((xp, 4.8, zp))
root = cq.Workplane("XZ").center(xp, zp).circle(0.965).extrude(1.0).translate((0, 4.8, 0))
top = top.union(port).union(root)

T = 0.25
def lead(s, y):
    def box(x0, x1, z0, z1, w):
        return cq.Workplane("XY").box(x1 - x0, w, z1 - z0, centered=(False, True, False)).translate((x0, 0, z0))
    X = 6.65                       # outer face of the leads, 13.3 / 2
    p = box(4.6, X, 4.80 - T, 4.80, 1.7).union(box(X - T, X, ZS - 0.6, 4.80, 1.7))        # clip over the substrate
    p = p.union(box(5.0, X, ZS - 0.6, ZS - 0.6 + T, 1.7)).union(box(5.0, 5.0 + T, 0, ZS - 0.6 + T, 0.46))
    p = p.union(box(5.0, X, 0, T, 0.46))                                                  # foot
    if s < 0:
        p = p.rotate((0, 0, 0), (0, 0, 1), 180)
    return p.translate((0, y, 0))

leads = None
for s in (-1, 1):
    for y in PY:
        leads = lead(s, y) if leads is None else leads.union(lead(s, y))
leads = leads.cut(sub)
asm = cq.Assembly(name="SSCMRNx")
asm.add(sub, name="substrate", color=cq.Color(0.90, 0.89, 0.84, 1))
asm.add(top, name="cover_top", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(bot, name="cover_bottom", color=cq.Color(0.15, 0.15, 0.15, 1))
asm.add(leads, name="leads", color=cq.Color(0.82, 0.82, 0.82, 1))
asm.save(sys.argv[1], "STEP")
