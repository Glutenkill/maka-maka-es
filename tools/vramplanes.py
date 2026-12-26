"""Pinta cada plano (0-3) de una zona de VRAM 4bpp por separado, en caracteres 8x16 o 8x8.
Uso: vramplanes.py vram.bin offset out_prefijo [8x8|8x16]"""
import sys
from PIL import Image
v=open(sys.argv[1],'rb').read(); base=int(sys.argv[2],16); pre=sys.argv[3]; mode=sys.argv[4] if len(sys.argv)>4 else '8x16'
def plane(t,k):
    d=v[base+t*32:base+t*32+32]; off=(16 if k>=2 else 0)+(k&1)
    return [[(d[off+y*2]>>(7-x))&1 for x in range(8)] for y in range(8)]
for k in range(4):
    im=Image.new('L',(16*9,16*17 if mode=='8x16' else 32*9),60); px=im.load()
    if mode=='8x16':
        for ch in range(256):
            pr,col=divmod(ch,16); t=pr*32+col
            for h,tt in ((0,t),(1,t+16)):
                g=plane(tt,k)
                for y in range(8):
                    for x in range(8): px[col*9+x,pr*17+h*8+y]=255*g[y][x]
    else:
        for t in range(512):
            r,c=divmod(t,16); g=plane(t,k)
            for y in range(8):
                for x in range(8): px[c*9+x,r*9+y]=255*g[y][x]
    im.resize((im.width*3,im.height*3),Image.NEAREST).save(f'{pre}{k}.png')
