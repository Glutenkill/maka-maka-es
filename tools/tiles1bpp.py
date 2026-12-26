import sys
from PIL import Image
d=open(sys.argv[1],'rb').read(); start=int(sys.argv[2],16); n=int(sys.argv[3],16); out=sys.argv[4]
mode=sys.argv[5] if len(sys.argv)>5 else '1bpp'
data=d[start:start+n]
if mode=='1bpp':
    cols=32; tiles=len(data)//8; rows=(tiles+cols-1)//cols
    im=Image.new('L',(cols*8,rows*8))
    px=im.load()
    for t in range(tiles):
        for y in range(8):
            b=data[t*8+y]
            for x in range(8):
                if b>>(7-x)&1: px[(t%cols)*8+x,(t//cols)*8+y]=255
elif mode=='2bpp':
    cols=32; tiles=len(data)//16; rows=(tiles+cols-1)//cols
    im=Image.new('L',(cols*8,rows*8)); px=im.load()
    for t in range(tiles):
        for y in range(8):
            a=data[t*16+y*2];b=data[t*16+y*2+1]
            for x in range(8):
                v=(a>>(7-x)&1)|((b>>(7-x)&1)<<1)
                px[(t%cols)*8+x,(t//cols)*8+y]=v*85
im.resize((im.width*2,im.height*2)).save(out)
