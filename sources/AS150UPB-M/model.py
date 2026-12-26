# Amass AS150UPB-M (2+4) vertical PCB plug: CadQuery model for KiCad.
# Source: LCSC datasheet C19268053 (datasheet.lcsc.com/datasheet/pdf/b1be0ab2ae50d078e76daaab725285de.pdf),
# p.2 face view (scale 18.00 mm = 472 px) and side view; product photos (LCSC, Shopee).
# Simplified: shapes not dimensioned in the datasheet are measured off the drawing.
# mm, z = 0 board top; contact 1 ("+") at x = -9, contact 2 ("-") at x = +9.
# Run: <kicad-library-tools-venv>/bin/python <this file> <out.step>
import math, sys, cadquery as cq

L, W, H = 32.5, 14.7, 21.7          # shell; 17.5 wide over the side ribs
R_OUT = 4.5                         # plan corner radius, outside
WALL = 1.0                          # cavity 12.8 wide on the drawing
R_IN = 4.5                          # plan corner radius, cavity
CAV_D = 15.0                        # cavity depth from the top
P_PITCH, S_PITCH = 18.0, 3.6
TAIL = 3.3                          # solder tails below the board (datasheet 3.3)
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

# contacts
# rounded: mating tips, collar, solder-tail ends
pins = cq.Workplane("XY")
for x in (-P_PITCH / 2, P_PITCH / 2):
    tail = cyl(2.5, -TAIL, floor + 0.01, x, 0).faces("<Z").edges().fillet(0.8)
    collar = cyl(3.6, floor, floor + 1.5, x, 0).faces(">Z").edges().fillet(0.5)
    pin = cyl(2.5, floor + 1.0, H - 3.5, x, 0).faces(">Z").edges().fillet(0.8)
    pin = pin.cut(cyl(0.8, H - 6.5, H, x, 0))                  # hollow tip
    pin = pin.faces(">Z").edges("not %LINE").edges(cq.selectors.RadiusNthSelector(0)).fillet(0.2)
    pins = pins.union(tail).union(collar).union(pin)
for x in (-S_PITCH / 2, S_PITCH / 2):
    for y in (-S_PITCH / 2, S_PITCH / 2):
        tail = cyl(0.75, -TAIL, floor + 0.01, x, y).faces("<Z").edges().fillet(0.4)
        pin = cyl(0.5, floor, HOLDER_TOP + 5.5, x, y).faces(">Z").edges().fillet(0.45)
        pins = pins.union(tail).union(pin)

asm = cq.Assembly()
asm.add(shell, name="body", color=cq.Color(0.95, 0.75, 0.10))
asm.add(pins, name="pins", color=cq.Color(0.85, 0.68, 0.25))
asm.save(sys.argv[1], "STEP")
print("written", sys.argv[1])
