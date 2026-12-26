# Amass AS150UPW(2+4)-M horizontal (right-angle) PCB plug: CadQuery model for KiCad.
# Source: LCSC datasheet C19268054 (datasheet.lcsc.com/datasheet/pdf/4602af3c8e14252c0c36f9e6096112e6.pdf):
# top and side views (32.90 x 21.70, 17.50 over the ribs), PCB holes; the shell is the same as
# AS150UPB-M (see ../AS150UPB-M/model.py), here built upright and laid down.
# Measured off the drawing (not dimensioned): body rear face 8.2 mm from the power-hole axis,
# solder tails 3.0 mm below the board ("焊脚高度"), power-leg bend about R4.5 on the centre line.
# Rear side, legs and tails after the LCSC photos (C19268054_back.jpg / _front.jpg): rear recess
# with a rim, gold collars round the power legs, round 1.4 signal legs bent in nested arcs,
# one diameter down through the 1.7 holes.
# Final frame: mm, z = 0 board top, mating face towards +y, body centre at x = y = 0;
# contact 1 ("+") at x = -9; holes at y = -19.05 (power), -13.55 (pins 3, 4), -17.55 (pins 5, 6).
# Run: <kicad-library-tools-venv>/bin/python <this file> <out.step>
import math, sys, cadquery as cq

L, W, H = 32.9, 14.7, 21.7          # shell; 17.5 high over the side ribs
R_OUT = 4.5                         # plan corner radius, outside
WALL = 1.0                          # cavity 12.8 wide on the drawing
R_IN = 4.5                          # plan corner radius, cavity
CAV_D = 15.0                        # cavity depth from the top
P_PITCH, S_PITCH = 18.0, 3.6
RIB_T = 1.4                         # side ribs: (17.5 - 14.7) / 2
SIDE_RIBS = [(23.5, 6.8), (20.0, 2.6)]   # (length, z centre), 1.0 high
KEY_IN = 1.0                        # keys stand this far into the cavity
KEY_TOP = H - 0.5                   # keys end just below the rim
HOLDER_TOP = 12.0                   # signal-pin holder top
HOLDER_X = 4.3                      # holder half length at the side walls
HOLDER_CUT_R = 5.7                  # concave ends: arc around each power contact (3.3 from centre at y = 0)

floor = H - CAV_D
cav_w, cav_l = W - 2 * WALL, L - 2 * WALL

def box(sx, sy, sz, x, y, z, rot=0):
    return cq.Workplane("XY").box(sx, sy, sz).rotate((0, 0, 0), (0, 0, 1), rot).translate((x, y, z))

def cyl(r, z0, z1, x, y):
    return cq.Workplane("XY").workplane(offset=z0).center(x, y).circle(r).extrude(z1 - z0)

# shell and cavity
shell = cq.Workplane("XY").rect(L, W).extrude(H).edges("|Z").fillet(R_OUT)
envelope = shell                                   # outer outline: keys are clipped to it
cavity = (cq.Workplane("XY").workplane(offset=floor).rect(cav_l, cav_w)
          .extrude(CAV_D).edges("|Z").fillet(R_IN))
shell = shell.cut(cavity)

# side ribs, two per long face
for s in (1, -1):
    for ln, zc in SIDE_RIBS:
        shell = shell.union(box(ln, RIB_T + 0.02, 1.0, 0, s * (W / 2 + RIB_T / 2 - 0.01), zc))

# keys inside the cavity
kz0, kz1 = floor, KEY_TOP
kh = kz1 - kz0
# "+" end (x < 0): a rib across each inner corner, at 45 deg
ccx, ccy = cav_l / 2 - R_IN, cav_w / 2 - R_IN       # inner corner arc centre
for s in (1, -1):
    a = math.radians(45)
    r = R_IN - KEY_IN / 2 + 0.5                    # 1.0 into the cavity, 1.0 into the wall
    x, y = -(ccx + r * math.cos(a)), s * (ccy + r * math.sin(a))
    shell = shell.union(box(3.2, KEY_IN + 1.0, kh, x, y, kz0 + kh / 2, rot=-45 * s).intersect(envelope))
# "-" end (x > 0): a tab in the middle of the end wall
tx0, tx1 = cav_l / 2 - 0.9, cav_l / 2 + 0.5
shell = shell.union(box(tx1 - tx0, 2.5, kh, (tx0 + tx1) / 2, 0, kz0 + kh / 2).intersect(envelope))

# signal-pin holder: across the cavity, ends concave around the power contacts
holder = box(2 * HOLDER_X, cav_w + 0.2, HOLDER_TOP - floor, 0, 0, (floor + HOLDER_TOP) / 2)
for x in (-P_PITCH / 2, P_PITCH / 2):
    holder = holder.cut(cyl(HOLDER_CUT_R, floor - 1, HOLDER_TOP + 1, x, 0))
holder = holder.intersect(cavity)                  # keep it inside the cavity outline
shell = shell.union(holder)

# "+" mark on the outer "+" end face
plus = cq.Workplane("YZ").workplane(offset=-L / 2 - 0.3).center(0, 11)
shell = shell.union(plus.rect(3.0, 0.6).extrude(0.4)).union(plus.rect(0.6, 3.0).extrude(0.4))

# rear side: recess with a rim, signal-strip boss in the middle (upright frame, z = 0 rear face)
RIM, RD = 1.0, 2.0                  # rim wall, recess depth
recess = (cq.Workplane("XY").rect(L - 2 * RIM, W - 2 * RIM).extrude(RD)
          .edges("|Z").fillet(R_OUT - RIM))
shell = shell.cut(recess)
boss = box(6.0, W - 2 * RIM, 1.0, 0, 0, RD - 0.5).intersect(recess)
shell = shell.union(boss)

# contacts, mating part (upright frame), as AS150UPB-M; stubs end at the recess floor z = RD
pins = cq.Workplane("XY")
for x in (-P_PITCH / 2, P_PITCH / 2):
    stub = cyl(2.5, RD - 0.01, floor + 0.01, x, 0)
    collar = cyl(3.6, floor, floor + 1.5, x, 0).faces(">Z").edges().fillet(0.5)
    pin = cyl(2.5, floor + 1.0, H - 3.5, x, 0).faces(">Z").edges().fillet(0.8)
    pin = pin.cut(cyl(0.8, H - 6.5, H, x, 0))                  # hollow tip
    pin = pin.faces(">Z").edges("not %LINE").edges(cq.selectors.RadiusNthSelector(0)).fillet(0.2)
    rear = cyl(3.3, RD - 1.2, RD, x, 0)                         # gold collar in the rear recess
    pins = pins.union(stub).union(collar).union(pin).union(rear)
for x in (-S_PITCH / 2, S_PITCH / 2):
    for y in (-S_PITCH / 2, S_PITCH / 2):
        pins = pins.union(cyl(0.5, RD, HOLDER_TOP + 5.5, x, y).faces(">Z").edges().fillet(0.45))

# lay down: upright +z (mating) -> +y, upright +y -> -z; rear face to y = -H/2, axis to z = ZC
ZC = 1.4 + W / 2                    # ribs 1.4 rest on the board
def lay(wp):
    return wp.rotate((0, 0, 0), (1, 0, 0), -90).translate((0, -H / 2, ZC))
shell, pins = lay(shell), lay(pins)
signal = cq.Workplane("XY")

# bent legs behind the body: straight from the recess floor, a 90 deg arc, straight down
Y0 = -H / 2 + RD - 0.3              # start inside the collar / boss
TAIL = 3.0                          # below the board
def bent(x, z, yh, R, z_end, profile):
    """Path in the plane x: (Y0, z) -> (yh + R, z) -> arc R -> (yh, z - R) -> (yh, z_end)."""
    c = cq.Vector(x, yh + R, z - R)
    k = math.sqrt(0.5)
    edges = [cq.Edge.makeLine(cq.Vector(x, Y0, z), cq.Vector(x, yh + R, z)),
             cq.Edge.makeThreePointArc(cq.Vector(x, yh + R, z),
                                       c + cq.Vector(0, -R * k, R * k),
                                       cq.Vector(x, yh, z - R)),
             cq.Edge.makeLine(cq.Vector(x, yh, z - R), cq.Vector(x, yh, z_end))]
    path = cq.Wire.assembleEdges(edges)
    plane = cq.Plane(origin=(x, Y0, z), xDir=(1, 0, 0), normal=(0, -1, 0))
    return profile(cq.Workplane(plane)).sweep(cq.Workplane().add(path), transition="round")

# power: round 5.0 leg, bend R4.5 (centre line), flat end with a chamfer
P_R, P_BEND = 2.5, 4.5
for x in (-P_PITCH / 2, P_PITCH / 2):
    leg = bent(x, ZC, -19.05, P_BEND, -TAIL, lambda w: w.circle(P_R))
    pins = pins.union(leg.faces("<Z").edges().chamfer(0.4))

# signal: round 1.4 legs, nested arcs, straight down through the 1.7 hole, one diameter to the end
S_R = 0.7
rows = [(ZC - S_PITCH / 2, -13.55, 1.6),     # pins 3, 4: lower row, nearer hole, inner arc
        (ZC + S_PITCH / 2, -17.55, 4.6)]     # pins 5, 6: upper row, farther hole, outer arc
for x in (-S_PITCH / 2, S_PITCH / 2):
    for z, yh, R in rows:
        leg = bent(x, z, yh, R, -TAIL, lambda w: w.circle(S_R))
        signal = signal.union(leg.faces("<Z").edges().fillet(0.4))

asm = cq.Assembly()
asm.add(shell, name="body", color=cq.Color(0.95, 0.75, 0.10))
asm.add(pins, name="pins", color=cq.Color(0.85, 0.68, 0.25))
asm.add(signal, name="signal", color=cq.Color(0.82, 0.82, 0.82))   # nickel-plated signal contacts
asm.save(sys.argv[1], "STEP")
print("written", sys.argv[1])
