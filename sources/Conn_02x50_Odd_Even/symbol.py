# generic connector symbols in the style of the official Connector_Generic, for sizes the official library lacks
# usage: symbol.py <out dir> <name>...
import sys
g=lambda v:('%.4f'%v).rstrip('0').rstrip('.') if abs(v)>1e-9 else '0'
FX='(effects\n{0}\t(font\n{0}\t\t(size 1.27 1.27)\n{0}\t)\n{1}{0})'
def fx(t,just=''): return FX.format('\t'*t,'\t'*t+f'\t(justify {just})\n' if just else '')
def prop(k,v,x,y,hide=True): return f'\t\t(property "{k}" "{v}"\n\t\t\t(at {g(x)} {g(y)} 0)\n\t\t\t(show_name no)\n\t\t\t(do_not_autoplace no)\n'+('\t\t\t(hide yes)\n' if hide else '')+'\t\t\t'+fx(3)+'\n\t\t)\n'
def rect(a,b,c,d,w,f): return f'\t\t\t(rectangle\n\t\t\t\t(start {g(a)} {g(b)})\n\t\t\t\t(end {g(c)} {g(d)})\n\t\t\t\t(stroke\n\t\t\t\t\t(width {w})\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type {f})\n\t\t\t\t)\n\t\t\t)\n'
def pin(x,y,r,l,name,num): return f'\t\t\t(pin passive line\n\t\t\t\t(at {g(x)} {g(y)} {r})\n\t\t\t\t(length {l})\n\t\t\t\t(name "{name}"\n\t\t\t\t\t{fx(5)}\n\t\t\t\t)\n\t\t\t\t(number "{num}"\n\t\t\t\t\t{fx(5)}\n\t\t\t\t)\n\t\t\t)\n'
def sym(name,desc,kw,filt,rows,units,mp=False,fp=''):
    top=2.54*((rows-1)//2); bot=top-2.54*(rows-1)
    o=f'(kicad_symbol_lib\n\t(version 20251024)\n\t(generator "kicad_symbol_editor")\n\t(generator_version "10.0")\n\t(symbol "{name}"\n\t\t(pin_names\n\t\t\t(offset 1.016)\n\t\t\t(hide yes)\n\t\t)\n\t\t(exclude_from_sim no)\n\t\t(in_bom yes)\n\t\t(on_board yes)\n\t\t(in_pos_files yes)\n\t\t(duplicate_pin_numbers_are_jumpers no)\n'
    o+=prop('Reference','J',1.27,top+2.54,False)
    v=prop('Value',name,2.54 if mp else 1.27,bot-2.54,False)
    if mp: v=v.replace(fx(3),fx(3,'left'))
    o+=v+prop('Footprint',fp,0,0)+prop('Datasheet','~',0,0)+prop('Description',desc,0,0)+prop('ki_keywords',kw,0,0)+prop('ki_fp_filters',filt,0,0)
    for u,(un,L,R) in enumerate(units,1):
        o+=f'\t\t(symbol "{name}_{u}_1"\n'+(f'\t\t\t(unit_name "{un}")\n' if un else '')+rect(-1.27,top+1.27,3.81,bot-1.27,0.254,'background')
        for i in range(rows):
            y=top-2.54*i
            o+=rect(-1.27,y+.127,0,y-.127,0.1524,'none')+rect(3.81,y+.127,2.54,y-.127,0.1524,'none')
        if mp: o+=f'\t\t\t(polyline\n\t\t\t\t(pts\n\t\t\t\t\t(xy 0.254 {g(bot-2.032)}) (xy 2.286 {g(bot-2.032)})\n\t\t\t\t)\n\t\t\t\t(stroke\n\t\t\t\t\t(width 0.1524)\n\t\t\t\t\t(type default)\n\t\t\t\t)\n\t\t\t\t(fill\n\t\t\t\t\t(type none)\n\t\t\t\t)\n\t\t\t)\n\t\t\t(text "Mounting"\n\t\t\t\t(at 1.27 {g(bot-1.651)} 0)\n\t\t\t\t(effects\n\t\t\t\t\t(font\n\t\t\t\t\t\t(size 0.381 0.381)\n\t\t\t\t\t)\n\t\t\t\t)\n\t\t\t)\n'
        for i in range(rows):
            y=top-2.54*i
            o+=pin(-5.08,y,0,3.81,f'Pin_{L[i]}',L[i])+pin(7.62,y,180,3.81,f'Pin_{R[i]}',R[i])
        if mp: o+=pin(1.27,bot-5.08,90,3.048,'MountPin','MP')
        o+='\t\t)\n'
    return o+'\t\t(embedded_fonts no)\n\t)\n)\n'
oe=lambda n:[('',[str(2*i+1) for i in range(n)],[str(2*i+2) for i in range(n)])]
OE='odd/even pin numbering scheme (row 1 odd numbers, row 2 even numbers)'
S={'Conn_02x45_Odd_Even_MountingPin':lambda n:sym(n,f'Generic connectable mounting pin connector, double row, 02x45, {OE}','connector','*2x??*1MP*',45,oe(45),True),
   'Conn_02x50_Odd_Even':lambda n:sym(n,f'Generic connector, double row, 02x50, {OE}','connector','*2x??*',50,oe(50)),
   'Conn_08x50_Row_Letter_First':lambda n:sym(n,'Generic connector array, 8 rows of 50, one unit per row, row letter first pin numbering scheme (A1...A50 to H1...H50)','connector array mezzanine SEARAY','*8x50*',25,[(f'Row {r}',[f'{r}{i}' for i in range(1,26)],[f'{r}{i}' for i in range(26,51)]) for r in 'ABCDEFGH'],fp='x12lib:Samtec_SEAF-50-05.0-x-08-x-A_8x50_P1.27mm_Vertical')}
for n in sys.argv[2:]: open(f'{sys.argv[1]}/{n}.kicad_sym','w').write(S[n](n))
