"""3D model of a castellated radio module: board, contacts, shield can, antenna connectors.

Dimensions: datasheets named in the passport. Shield position and antenna connectors of the HLK
modules are scaled off the datasheet pictures, their board thickness (0.8 mm) is assumed.
Run: <CadQuery python> -I module_model.py <HLK-7628N|HLK-7688A|NV08C-CSM|RTL8188-module> <out.step>
Axes: origin at the body centre, z = 0 on the board, +y = top of the footprint.
"""
import sys
import cadquery as cq

GREEN, BLUE, STEEL = (0.05, 0.30, 0.15), (0.05, 0.15, 0.40), (0.75, 0.75, 0.77)
GOLD, DARK, WHITE = (0.85, 0.68, 0.30), (0.2, 0.2, 0.2), (0.9, 0.9, 0.88)


def hlk(length, ep_x, small_x, ufl, shield):
    h, x, y = 18.7, lambda v: v - length / 2, lambda v: v - 9.35
    edge = [("t", x(32.1 - 1.4 * i)) for i in range(23)] + [("l", y(15.7 - 1.4 * i)) for i in range(10)]
    edge += [("b", x(1.3 + 1.4 * i)) for i in range(23)]
    under = [(x(ep_x), y(9.1), 5.6, 5.6), (x(small_x), y(6.8), 3.1, 1.6), (x(small_x), y(13.4), 3.1, 1.6)]
    return dict(size=(length, h), t=0.8, total=2.8, color=BLUE, edge=edge, w=1.0, d=1.0, hole=0.3, under=under,
                ufl=ufl, shield=shield, dot=(length / 2 - 2.0, 7.0))


PARTS = {
    "HLK-7628N": lambda: hlk(35.2, 14.0, 29.35, [(-15.8, 7.2), (-15.8, -7.2)],
                             [(-11.7, -8.7, 17.0, 6.4), (-9.0, 6.4, 17.0, 8.7), (-13.8, -4.6, -11.7, 5.0)]),
    "HLK-7688A": lambda: hlk(33.2, 12.0, 27.35, [(-14.0, 7.2)],
                             [(-11.6, 4.9, 16.2, 8.6), (-15.8, -5.0, 16.2, 4.9), (-13.8, -8.6, 16.2, -5.0)]),
    "NV08C-CSM": lambda: dict(
        size=(26.6, 20.0), t=1.0, total=3.0, color=GREEN, w=0.75, d=1.0, hole=0.225, under=[], ufl=[],
        side_x=13.0,  # the contact strips of the short sides stand 0.3 mm back
        edge=[("b", v) for v in [-9 + 1.1 * i for i in range(7)] + [2.5, 3.6, 9.3, 10.4]]
        + [("r", v) for v in (-5.2, -4.1, 3.0, 4.1, 5.2)]
        + [("t", v) for v in [10.1, 9.0, 4.5, 3.4] + [-2.4 - 1.1 * i for i in range(7)]]
        + [("l", v) for v in (5.3, 4.2, 3.1, 2.0, -3.1, -4.2, -5.3, -6.4)],
        shield=[(-12.5, -9.6, 12.5, 9.6)], dot=(-11.0, -7.7)),
    "RTL8188-module": lambda: dict(
        size=(12.2, 13.0), t=0.5, total=1.7, color=GREEN, w=1.0, d=0.7, hole=0.3, under=[], ufl=[],
        edge=[("l", 3.88), ("l", 1.88), ("r", -5.42), ("r", -2.62), ("r", 0.88), ("r", 3.38)],
        shield=[(-5.35, -6.15, 5.35, 6.15)], dot=(-4.6, 4.2)),
}


def box(x0, y0, x1, y1, z0, z1):
    return cq.Workplane("XY", origin=((x0 + x1) / 2, (y0 + y1) / 2, z0)).rect(x1 - x0, y1 - y0).extrude(z1 - z0)


name, out = sys.argv[1:3]
P = PARTS[name]()
L, H = P["size"]
sx = P.get("side_x", L / 2)
T, W, D, R = P["t"], P["w"], P["d"], P["hole"]
board = box(-L / 2, -H / 2, L / 2, H / 2, 0, T)
if sx < L / 2:
    for s in (-1, 1):
        ys = [v for e, v in P["edge"] if e == ("r" if s > 0 else "l")]
        groups = [[v for v in ys if v > 0], [v for v in ys if v < 0]]
        for g in groups:
            board = board.cut(box(*sorted((s * sx, s * L / 2))[:1], min(g) - 0.9, sorted((s * sx, s * L / 2))[1], max(g) + 0.9, 0, T))
CU = 0.04
metal, holes = None, None
for e, v in P["edge"]:
    if e in "tb":
        s = 1 if e == "t" else -1
        cx, cy = v, s * H / 2
        r = (v - W / 2, min(cy, cy - s * D), v + W / 2, max(cy, cy - s * D))
    else:
        s = 1 if e == "r" else -1
        cx, cy = s * sx, v
        r = (min(cx, cx - s * D), v - W / 2, max(cx, cx - s * D), v + W / 2)
    side = box(r[0], r[1], r[2], r[3], 0, T)
    pad = box(*r, 0, CU).union(box(*r, T - CU, T))
    ring = cq.Workplane("XY", origin=(cx, cy, 0)).circle(R + 0.04).extrude(T).intersect(side)
    hole = cq.Workplane("XY", origin=(cx, cy, 0)).circle(R).extrude(T)
    m = pad.union(ring).cut(hole)
    metal = m if metal is None else metal.add(m)
    holes = hole if holes is None else holes.add(hole)
for cx, cy, w, h in P["under"]:
    metal = metal.add(box(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2, 0, CU))
metal = cq.Workplane(cq.Compound.makeCompound(metal.solids().vals() if metal.solids().size() > 1 else metal.vals()))
allm = cq.Compound.makeCompound([s for s in metal.solids().vals()])
board = board.cut(cq.Workplane(cq.Compound.makeCompound(holes.solids().vals()))).cut(cq.Workplane(allm))
shield = None
for b in P["shield"]:
    s = box(*b, T, P["total"])
    shield = s if shield is None else shield.union(s)
shield = shield.clean().edges("|Z").fillet(0.25)
dot = cq.Workplane("XY", origin=(*P["dot"], P["total"] - 0.02)).circle(0.5).extrude(0.03)
shield = shield.cut(dot)

asm = cq.Assembly(name=name)
asm.add(board, name="board", color=cq.Color(*P["color"], 1))
asm.add(cq.Workplane(allm), name="contacts", color=cq.Color(*GOLD, 1))
asm.add(shield, name="shield", color=cq.Color(*STEEL, 1))
asm.add(dot, name="pin1_mark", color=cq.Color(*DARK, 1))
for i, (x, y) in enumerate(P["ufl"]):
    asm.add(box(x - 1.3, y - 1.3, x + 1.3, y + 1.3, T, T + 0.35), name=f"ufl_base{i}", color=cq.Color(*WHITE, 1))
    c = cq.Workplane("XY", origin=(x, y, T + 0.35)).circle(1.0).circle(0.8).extrude(0.9)
    c = c.add(cq.Workplane("XY", origin=(x, y, T + 0.35)).circle(0.25).extrude(0.7))
    asm.add(cq.Workplane(cq.Compound.makeCompound(c.solids().vals())), name=f"ufl{i}", color=cq.Color(*GOLD, 1))
asm.save(out, "STEP")
