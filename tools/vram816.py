"""Pinta una zona de VRAM 4bpp como caracteres 8x16 (tile n arriba, n+16 abajo). Uso: vram816.py vram.bin offset out.png"""
import sys
from PIL import Image
v=open(sys.argv[1],'rb').read(); base=int(sys.argv[2],16)
def tile(t):
    d=v[base+t*32:base+t*32+32]; out=[]
    for y in range(8):
        p=[d[y*2],d[y*2+1],d[16+y*2],d[16+y*2+1]]
        out.append([sum(((p[k]>>(7-x))&1)<<k for k in range(4)) for x in range(8)])
    return out
im=Image.new('L',(16*10,32*18),40); px=im.load()
for r in range(32):
    for c in range(16):
        t=(r//1)*32+c if False else (r*2//2)*0
for i in range(16*32):
    row,col=i//16,i%16
    top=(row//1)*32*0
for ch in range(16*16):   # 16 filas de pares
    pr,col=ch//16,ch%16
    t=pr*32+col
    for half,tt in ((0,t),(1,t+16)):
        g=tile(tt)
        for y in range(8):
            for x in range(8):
                px[col*10+x,pr*18+half*8+y]=g[y][x]*16
im.crop((0,0,160,16*18)).resize((480,16*18*3),Image.NEAREST).save(sys.argv[3])
