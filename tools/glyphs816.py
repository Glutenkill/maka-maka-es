"""Pinta glifos 8x16 de VRAM 4bpp (glifo n = tile 2n arriba + 2n+1 abajo), un plano concreto.
Uso: glyphs816.py vram.bin base out.png plano [ntiles_hex]"""
import sys
from PIL import Image
v=open(sys.argv[1],'rb').read(); base=int(sys.argv[2],16); k=int(sys.argv[4]); nt=int(sys.argv[5],16) if len(sys.argv)>5 else 0x200
def tile(t):
    d=v[base+t*32:base+t*32+32]
    return [[(d[(16 if k>=2 else 0)+y*2+(k&1)]>>(7-x))&1 for x in range(8)] for y in range(8)]
cols=16; n=nt//2; rows=(n+cols-1)//cols
im=Image.new('L',(cols*10,rows*18),70); px=im.load()
for g in range(n):
    r,c=divmod(g,cols)
    for h in (0,1):
        T=tile(g*2+h)
        for y in range(8):
            for x in range(8): px[c*10+1+x,r*18+1+h*8+y]=255*T[y][x]
im=im.resize((im.width*3,im.height*3),Image.NEAREST); im.save(sys.argv[3])
