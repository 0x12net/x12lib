# AS150UPW-M horizontal: the box generator was given body + pad area (32.9 x 33.9) so the courtyard
# unites; here F.Fab and F.SilkS are cut back to the body 32.9 x 21.7 and "+"/"-" marks are added.
# Courtyard (body + pads + 0.5) and the silk pin-1 arrow under pad 1 stay as generated.
import re, sys
p = sys.argv[1]; s = open(p).read()
HX, HY, C = 16.45, 10.85, 1.0       # body half sizes, Fab pin-1 chamfer (corner next to pad 1)
parts = re.split(r'(?m)^(?=\t\()', s)
def gone(e):
    return ((e.startswith('\t(fp_line') and '(layer "F.SilkS")' in e) or
            (e.startswith('\t(fp_poly') and '(layer "F.Fab")' in e))
s = ''.join(e for e in parts if not gone(e))
def line(a, b, layer, w):
    return (f'\t(fp_line\n\t\t(start {a[0]:g} {a[1]:g})\n\t\t(end {b[0]:g} {b[1]:g})\n'
            f'\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t)\n')
def poly(pts, layer, w):
    xy = ''.join(f'\t\t\t(xy {x:g} {y:g})\n' for x, y in pts)
    return (f'\t(fp_poly\n\t\t(pts\n{xy}\t\t)\n\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n'
            f'\t\t(fill no)\n\t\t(layer "{layer}")\n\t)\n')
def text(t, x, y):
    return (f'\t(fp_text user "{t}"\n\t\t(at {x:g} {y:g} 0)\n\t\t(layer "F.SilkS")\n\t\t(effects\n'
            f'\t\t\t(font\n\t\t\t\t(size 1.5 1.5)\n\t\t\t\t(thickness 0.25)\n\t\t\t)\n\t\t)\n\t)\n')
new = poly([(-HX, -HY), (HX, -HY), (HX, HY), (-HX + C, HY), (-HX, HY - C)], "F.Fab", 0.1)
o = 0.11; sx, sy = HX + o, HY + o
new += ''.join(line(a, b, "F.SilkS", 0.12) for a, b in
               (((-sx, -sy), (sx, -sy)), ((sx, -sy), (sx, sy)), ((sx, sy), (-sx, sy)), ((-sx, sy), (-sx, -sy))))
new += text("+", -14.6, 19.05) + text("-", 14.6, 19.05)
i = s.index('\t(fp_text user "${REFERENCE}"'); s = s[:i] + new + s[i:]
s = re.sub(r'(fp_text user "\$\{REFERENCE\}"\n\t\t\(at )0 6.1 0', r'\g<1>0 0 0', s)
open(p, 'w').write(s)
