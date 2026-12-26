# Amass XT90PW-M.G.Y horizontal (right-angle) PCB plug: CadQuery model for KiCad.
# Source: LCSC datasheet C3040689 (Amass product specification XT90PW30-M.G.*):
# p.2 dimensional drawing (21.30 over the side bumps, 10.20 high, 27.10 long, soldering height 3.0),
# p.3 installation drawing (20.80 wide, pitch 10.90, tails 2-D3.50, holes 2-D3.80, peg slots
# 2-0.60x1.40 at 9.40 from the pin axis, body 15.20 + 9.40 + 2.51 from the mating face to the rear).
# Measured off the drawings (not dimensioned): rear cover 5.6-6.2 deep, rounded in plan (3.0 in from
# each side) and in elevation (rear face 6.3 high); mating opening walls 0.7, chamfered corners
# 2.6 x 2.0 at one end (pin 1 end, LCSC photo C3040689_front.jpg); no divider between the contacts;
# pin axis 5.1 above the board; cavity depth 12 (estimate).
# Frame: mm, origin at pin 1 (as the footprint), z = 0 board top, +y = mating face (KiCad -y).
# Polarity marks "-" / "+" on the side faces at the pegs, as the footprint silk (pin 1 "-").
# Run: <kicad-library-tools-venv>/bin/python -I <this file> <out.step>
import math, sys, cadquery as cq

X0, X1 = -4.95, 15.85               # body sides (20.80)
Y_REAR, Y_FACE = -2.51, 24.6        # rear, mating face (27.11)
H = 10.2
PITCH = 10.9
ZP = 5.1                            # contact axis
CAV_D = 12.0                        # cavity depth from the face
WALL_X, WALL_ZB, WALL_ZT = 0.7, 0.85, 0.6
CH_X, CH_Z = 2.6, 2.0               # keying chamfers at the pin 1 end of the opening
PLAN_DX, PLAN_DY = 3.0, 5.6         # rear cover, plan: in from each side, length of the curve
SIDE_DZ, SIDE_DY = 3.9, 6.2         # rear cover, elevation: drop at the rear, length of the curve
SEAM_Y = Y_REAR + 5.9               # rear-cover joint
PEG_Y = 9.4

def box(sx, sy, sz, x, y, z):
    return cq.Workplane("XY").box(sx, sy, sz).translate((x, y, z))

def arc_mid(start, end, centre):
    """Middle point of the arc start -> end (shorter way) about centre, 2D."""
    a0 = math.atan2(start[1] - centre[1], start[0] - centre[0])
    a1 = math.atan2(end[1] - centre[1], end[0] - centre[0])
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    r = math.dist(start, centre)
    return (centre[0] + r * math.cos(a0 + da / 2), centre[1] + r * math.sin(a0 + da / 2))

# plan outline: arcs tangent to the sides, meeting the flat rear face at a corner
Rp = (PLAN_DX ** 2 + PLAN_DY ** 2) / (2 * PLAN_DX)
pl_s, pl_e = (X0, Y_REAR + PLAN_DY), (X0 + PLAN_DX, Y_REAR)
pr_s, pr_e = (X1 - PLAN_DX, Y_REAR), (X1, Y_REAR + PLAN_DY)
plan = (cq.Workplane("XY").moveTo(X0, Y_FACE).lineTo(*pl_s)
        .threePointArc(arc_mid(pl_s, pl_e, (X0 + Rp, Y_REAR + PLAN_DY)), pl_e)
        .lineTo(*pr_s)
        .threePointArc(arc_mid(pr_s, pr_e, (X1 - Rp, Y_REAR + PLAN_DY)), pr_e)
        .lineTo(X1, Y_FACE).close().extrude(H))

# elevation (y, z): rear top edge rounded, tangent to the top
Rs = (SIDE_DZ ** 2 + SIDE_DY ** 2) / (2 * SIDE_DZ)
s_s, s_e = (Y_REAR, H - SIDE_DZ), (Y_REAR + SIDE_DY, H)
side = (cq.Workplane("YZ").workplane(offset=X0 - 1).moveTo(Y_FACE, 0).lineTo(Y_REAR, 0).lineTo(*s_s)
        .threePointArc(arc_mid(s_s, s_e, (Y_REAR + SIDE_DY, H - Rs)), s_e)
        .lineTo(Y_FACE, H).close().extrude(X1 - X0 + 2))
body = plan.intersect(side)
body = body.edges("|Y").edges(">Z").fillet(0.6)          # top long edges

# mating opening: rounded rectangle, both corners at the pin 1 end chamfered (polarity key)
xa, xb = X0 + WALL_X, X1 - WALL_X
za, zb = WALL_ZB, H - WALL_ZT
face_plane = cq.Plane(origin=(0, Y_FACE + 0.1, 0), xDir=(1, 0, 0), normal=(0, -1, 0))  # local y = +z
opening = (cq.Workplane(face_plane)
           .polyline([(xa + CH_X, za), (xb, za), (xb, zb), (xa + CH_X, zb), (xa, zb - CH_Z), (xa, za + CH_Z)])
           .close().extrude(CAV_D + 0.1).edges("|Y").fillet(0.5))
body = body.cut(opening)
Y_FLOOR = Y_FACE - CAV_D

# rear-cover seam on the top and the sides, side bumps at the pegs
seam = box(X1 - X0 + 2, 0.3, H + 2, (X0 + X1) / 2, SEAM_Y, H / 2).cut(
    box(X1 - X0 - 0.4, 0.4, H - 0.2, (X0 + X1) / 2, SEAM_Y, (H - 0.2) / 2 - 0.01))
body = body.cut(seam)
# polarity marks on the side faces, raised 0.2: "-" at the pin 1 side, "+" at the pin 2 side
# (as the footprint silk); bars 3.0 x 0.6, read with the board at the bottom
MARK_L, MARK_W, MARK_T, MARK_Y = 3.0, 0.6, 0.2, PEG_Y - 1.0
for x, plus in ((X0 - MARK_T / 2 + 0.01, False), (X1 + MARK_T / 2 - 0.01, True)):
    body = body.union(box(MARK_T, MARK_L, MARK_W, x, MARK_Y, ZP))
    if plus:
        body = body.union(box(MARK_T, MARK_W, MARK_L, x, MARK_Y, ZP))

# contacts: male pins D4.5 in the cavity, slotted hollow tips
pins = cq.Workplane("XY")
for x in (0, PITCH):
    p = cq.Workplane("XY").add(cq.Solid.makeCylinder(2.25, CAV_D - 1.0 + 0.5, cq.Vector(x, Y_FLOOR - 0.5, ZP), cq.Vector(0, 1, 0)))
    p = p.faces(">Y").edges().chamfer(0.5)
    p = p.cut(cq.Workplane("XY").add(cq.Solid.makeCylinder(1.2, 7, cq.Vector(x, Y_FACE - 7.5, ZP), cq.Vector(0, 1, 0))))
    for a in (0, 90):
        slot = box(5.0, 6.0, 0.5, x, Y_FACE - 1.0 - 3.0, ZP).rotate((x, 0, ZP), (x, 1, ZP), a)
        p = p.cut(slot)
    # solder tails D3.5 straight down from the rear, 3.0 below the board
    tail = cq.Workplane("XY").workplane(offset=-3.0).center(x, 0).circle(1.75).extrude(3.0 + 2.0)
    pins = pins.union(p).union(tail.faces("<Z").edges().chamfer(0.4))

# pegs: flat blades in the 0.6 x 1.4 slots
pegs = cq.Workplane("XY")
for x in (-4.0, 14.9):
    pegs = pegs.union(box(0.45, 1.2, 3.8, x, PEG_Y, -2.8 + 1.9).faces("<Z").edges("|X").chamfer(0.3))

asm = cq.Assembly()
asm.add(body, name="body", color=cq.Color(0.95, 0.75, 0.10))
asm.add(pins, name="pins", color=cq.Color(0.85, 0.68, 0.25))
asm.add(pegs, name="pegs", color=cq.Color(0.82, 0.82, 0.82))
asm.save(sys.argv[1], "STEP")
print("written", sys.argv[1])
