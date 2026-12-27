# Honeywell SMT RN: the box generator draws the body only (origin and F.Fab = body without the port).
# This adds the port outline on F.SilkS, moves the reference above it and replaces the courtyard by body + pads + port + 0.25 mm.
# python footprint_outline.py <file>.kicad_mod
import re, sys
p = sys.argv[1]; s = open(p).read()
X, R, Y0, Y1 = 2.1, 1.26, -5.11, -8.21          # port: x of the axis, outline half width, base, tip
SILK = [[(X - R, Y0), (X - R, Y1), (X + R, Y1), (X + R, Y0)]]
CRTYD = [(-6.99, -5.25), (0.6, -5.25), (0.6, -8.35), (3.6, -8.35), (3.6, -5.25), (6.99, -5.25), (6.99, 5.25), (-6.99, 5.25)]
parts = re.split(r'(?m)^(?=\t\()', s)
s = ''.join(e for e in parts if not (e.startswith('\t(fp_') and '(layer "F.CrtYd")' in e))
def line(a, b, layer, w):
    return (f'\t(fp_line\n\t\t(start {a[0]:g} {a[1]:g})\n\t\t(end {b[0]:g} {b[1]:g})\n'
            f'\t\t(stroke\n\t\t\t(width {w})\n\t\t\t(type solid)\n\t\t)\n\t\t(layer "{layer}")\n\t)\n')
s = re.sub(r'(\(property "Reference" "REF\*\*"\s*\(at )[^)]*', r'\g<1>0 -9.25 0', s, count=1)
new = ''.join(line(a, b, "F.SilkS", 0.12) for l in SILK for a, b in zip(l, l[1:]))
new += ''.join(line(a, b, "F.CrtYd", 0.05) for a, b in zip(CRTYD, CRTYD[1:] + CRTYD[:1]))
i = s.index('\t(fp_text user "${REFERENCE}"'); s = s[:i] + new + s[i:]
open(p, 'w').write(s)
