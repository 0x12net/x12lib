# Replace the rectangular F.Fab/F.SilkS/F.CrtYd outline of the AS150UPB-M footprint
# with the connector's plan shape: Fab and Silk = shell 32.5 x 14.7 R4.5; CrtYd = shell + side ribs (17.5 x 23.5) + 0.5.
import math, re, sys
p = sys.argv[1]; s = open(p).read()
HX, HY, R = 16.25, 7.35, 4.5        # shell half sizes, corner radius
RIBX, RIBY = 11.75, 8.75            # rib half length (= start of the corner arcs), outer face
def r2(v): return round(v + 0.0, 2)
def contour(d, ribs=True):
    """segments (('line', a, b) | ('arc', a, mid, b)) of the outline offset outwards by d, y down"""
    cx, cy, rr = HX - R, HY - R, R + d
    xa = RIBX + d if ribs else cx
    ty = (RIBY if ribs else HY) + d
    ya = cy + math.sqrt(rr * rr - (xa - cx) ** 2)
    a0 = math.atan2(ya - cy, xa - cx); am = a0 / 2
    segs = []
    for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):   # quadrants clockwise from top-right
        pts = [(0, ty), (xa, ty), (xa, ya)]
        arc = ((xa, ya), (cx + rr * math.cos(am), cy + rr * math.sin(am)), (HX + d, cy))
        end = (HX + d, 0)
        q = [('line', pts[0], pts[1]), ('line', pts[1], pts[2]), ('arc',) + arc, ('line', arc[2], end)]
        q = [t for t in q if not (t[0] == 'line' and t[1] == t[2])]   # no zero-length lines
        f = lambda pt: (r2(sx * pt[0]), r2(sy * pt[1]))
        q = [(t[0],) + tuple(f(pt) for pt in t[1:]) for t in q]
        if sx * sy > 0:                                    # keep the path direction consistent
            q = [(t[0],) + tuple(reversed(t[1:])) for t in reversed(q)]
        segs += q
    # merge collinear neighbours (the quadrants meet in the middle of the straight edges)
    def col(a, b):
        return a[0] == b[0] == 'line' and a[2] == b[1] and (
            a[1][0] == a[2][0] == b[2][0] or a[1][1] == a[2][1] == b[2][1])
    out = []
    for t in segs:
        if out and col(out[-1], t): out[-1] = ('line', out[-1][1], t[2])
        else: out.append(t)
    if col(out[-1], out[0]): out[0] = ('line', out[-1][1], out[0][2]); out.pop()
    return out
def emit(segs, layer, w):
    out = []
    for t in segs:
        if t[0] == 'line':
            (x1, y1), (x2, y2) = t[1], t[2]
            out.append(f'\t(fp_line\n\t\t(start {x1:g} {y1:g})\n\t\t(end {x2:g} {y2:g})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t)\n')
        else:
            (x1, y1), (xm, ym), (x2, y2) = t[1], t[2], t[3]
            out.append(f'\t(fp_arc\n\t\t(start {x1:g} {y1:g})\n\t\t(mid {xm:g} {ym:g})\n\t\t(end {x2:g} {y2:g})\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t)\n')
    return ''.join(out)
# drop the generated rectangle outlines, element by element (keep the silk pin-1 arrow: fp_poly, fill yes)
parts = re.split(r'(?m)^(?=\t\()', s)
def gone(e):
    outline = any(f'(layer "{l}")' in e for l in ("F.SilkS", "F.Fab", "F.CrtYd"))
    return ((e.startswith(('\t(fp_line', '\t(fp_arc', '\t(fp_rect')) and outline) or
            (e.startswith('\t(fp_poly') and '(layer "F.Fab")' in e))   # silk pin-1 arrow stays
s = ''.join(e for e in parts if not gone(e))
# Fab and Silk: shell only, the side ribs left out (owner's choice); courtyard includes the ribs
new = emit(contour(0.0, False), "F.Fab", 0.1) + emit(contour(0.11, False), "F.SilkS", 0.12) + emit(contour(0.5), "F.CrtYd", 0.05)
# F.Fab pin-1 mark: small triangle inside the "+" end, pointing at pad 1
new += ('\t(fp_poly\n\t\t(pts\n\t\t\t(xy -16.25 -1)\n\t\t\t(xy -15.25 0)\n\t\t\t(xy -16.25 1)\n\t\t)\n'
        '\t\t(stroke\n\t\t\t(width 0.1)\n\t\t\t(type solid)\n\t\t)\n\t\t(fill no)\n\t\t(layer "F.Fab")\n\t)\n')
i = s.index('\t(fp_text user "+"'); s = s[:i] + new + s[i:]
open(p, 'w').write(s)
print(s.count('(fp_arc'), 'arcs,', s.count('(fp_line'), 'lines')
