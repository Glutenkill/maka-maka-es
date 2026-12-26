"""Fuente latina para Maka Maka: redibuja el plano 2 (tinta) y el 3 (fondo) de los glifos 8x16.
Código -> glifo: 0x20-0x3F => c-0x20 ; 0x60-0x92 => c-0x3B ; 0xA0-0xD5 => c-0x48. Glifo g = tiles 2g (arriba) y 2g+1 (abajo)."""
import sys
sys.path.insert(0,'/home/claude/tools')
import latinfont as LF
G=LF.G
def g(ch,top,art): G[ch]=(top,[r for r in art.strip('\n').split('\n')])
g('«',6,"""
..#..#
.#..#.
#..#..
.#..#.
..#..#""")
g('»',6,"""
#..#..
.#..#.
..#..#
.#..#.
#..#..""")
g('(',3,"""
...#
..#.
.#..
.#..
.#..
.#..
.#..
.#..
..#.
...#""")
g(')',3,"""
#...
.#..
..#.
..#.
..#.
..#.
..#.
..#.
.#..
#...""")
g('“',3,"""
.#.#
#.#.
#.#.""")
g('”',3,"""
.#.#
.#.#
#.#.""")
g('-',8,"""
.####.""")
g('.',11,"""
.##
.##""")
g('…',11,"""
#.#.#.""")
g('+',5,"""
..#..
..#..
#####
..#..
..#..""")
g('º',3,"""
.##.
#..#
.##.
....
####""")
LF.accented('U', ['.#..#.'], 2, 'Ü')
CMAP={' ':0x20,'!':0x21,'?':0x22,'«':0x24,'»':0x25,'“':0x26,'”':0x27,'♥':0x28,':':0x29,',':0x2b,'.':0x2c,'~':0x2d,'-':0x2e,'/':0x2f,'…':0x31,'▶':0x30,'※':0x23}
for i in range(10): CMAP[str(i)]=0x36+i
for i,c in enumerate('abcdefghijklmnopqrstuvwxyz'): CMAP[c]=0x60+i
for i,c in enumerate('áéíóúñü¿¡()";º'): CMAP[c]=0x7a+i
CMAP['+']=0x88; CMAP['▼']=0x2a; CMAP["'"]=0x89; CMAP['Ⅰ']=0x33; CMAP['Ⅱ']=0x34; CMAP['Ⅴ']=0x35
for i,c in enumerate('ABCDEFGHIJKLMNOPQRSTUVWXYZ'): CMAP[c]=0xa0+i
for i,c in enumerate('ÁÉÍÓÚÑÜ'): CMAP[c]=0xba+i
REDRAW=[c for c in CMAP if c not in ':,~/♥0123456789 ⅠⅡⅤ▼']
def glyph_index(code):
    if 0x20<=code<=0x3f: return code-0x20
    if 0x60<=code<=0x92: return code-0x3b
    if 0xa0<=code<=0xd5: return code-0x48
    raise ValueError(hex(code))
def build(font):
    f=bytearray(font)
    for ch in REDRAW:
        if ch not in G: 
            if ch=='"': G['"']=G['“'] if '“' in G else None
            if ch not in G or G[ch] is None: continue
        m=LF.rows16(ch,ink=1,bg=0)   # 16x8 con 1=tinta
        gi=glyph_index(CMAP[ch])
        for h in (0,1):
            t=2*gi+h
            for y in range(8):
                row=m[h*8+y]; p2=0; p3=0
                for x in range(8):
                    if row[x]: p2|=0x80>>x
                    else: p3|=0x80>>x
                f[t*32+16+y*2]=p2; f[t*32+17+y*2]=p3
    return bytes(f)
if __name__=='__main__':
    open(sys.argv[2],'wb').write(build(open(sys.argv[1],'rb').read()))
