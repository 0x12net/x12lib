# Writes the `box` spec of the MT7688AN footprint and, after `fp.py gen box`, splits the paste of the
# exposed pad. Drawing: MediaTek MT7688 Datasheet v1.4, p. 43 to 46 (DR-QFN156, 12 x 12 mm).
# Usage: footprint.py spec > footprint.yaml ; footprint.py paste <file>.kicad_mod
# Outer row: 20 leads a side (odd numbers on the left, see pads()), tips at the body edge, b 0.22, L 0.30;
# inner row: 19 leads a side, 0.5 (eR) further in, half a pitch aside.
# No land pattern in the datasheet: outer pad 5.70 to 6.20 (0.2 beyond the body),
# inner pad 5.15 to 5.50, 0.25 wide; the gap between the rows is 0.2.
import re, sys
P, W = 0.5, 0.25
OUT, INN = (5.95, 0.50), (5.325, 0.35)            # centre, length
def pads():
    for side in range(4):
        for i in range(39):                       # 39 leads a side, 0.25 apart, rows alternate
            c, l = (OUT, INN)[i % 2]
            t = 4.75 - i * P / 2                  # y up; pin 1 at the top of the left side
            x, y, sx, sy = [(-c, t, l, W), (-t, -c, W, l), (c, -t, l, W), (t, c, W, l)][side]
            yield side * 39 + i + 1, x, y, sx, sy
if sys.argv[1] == "spec":
    print("MediaTek_DR-QFN-156-1EP_12x12mm_P0.5mm_EP5.8x5.8mm:")
    print('  description: "MediaTek DR-QFN156, dual row QFN, 156 leads in two staggered rows, 12x12mm body, 0.5mm pitch, exposed pad 5.8x5.8mm"')
    print('  datasheet: "https://w.electrodragon.com/w/images/1/17/MT7688_Datasheet_v1_4.pdf#page=43"')
    print('  tags: "mcu QFN DR-QFN dual row NoLead"\n  smd_tht: smd\n  courtyard: 0.25\n  at: [-6.0, 6.0]\n  size: [12.0, 12.0]\n  pins: [')
    for n, x, y, sx, sy in pads(): print(f'    ["smd", "{n}", {x:g}, {y:g}, {sx:g}, {sy:g}],')
    print('    ["smd", "157", 0, 0, 5.8, 5.8]\n  ]')
else:
    s = open(sys.argv[2]).read()
    m = re.search(r'\t\(pad "157" smd roundrect.*?\n\t\)\n', s, re.S)
    ep = '\t(pad "157" smd rect\n\t\t(at 0 0)\n\t\t(size 5.8 5.8)\n\t\t(property pad_prop_heatsink)\n\t\t(layers "F.Cu" "F.Mask")\n\t\t(zone_connect 2)\n\t)\n'
    for i in range(4):
        for j in range(4):
            ep += f'\t(pad "" smd roundrect\n\t\t(at {-2.175 + 1.45 * i:g} {-2.175 + 1.45 * j:g})\n\t\t(size 1.17 1.17)\n\t\t(layers "F.Paste")\n\t\t(roundrect_rratio 0.213675)\n\t)\n'
    open(sys.argv[2], "w").write(s[:m.start()] + ep + s[m.end():])
