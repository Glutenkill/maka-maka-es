"""Decodificador provisional del texto de Maka Maka (con diccionario en $04:B3DD)."""
H='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん'
K='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン'
D=None
def loaddict(d):
    global D
    D={}; i=0x2335f
    while 0xb0<=d[i+2]<=0xbf:
        c=d[i]; p=d[i+1]|d[i+2]<<8; o=0x20000+p-0x8000; D[c]=d[o+1:o+1+d[o]]; i+=3
def ch(b):
    if 0x60<=b<0x60+len(H): return H[b-0x60]
    if 0xa0<=b<0xa0+len(K): return K[b-0xa0]
    return {0x20:' ',0x21:'!',0x2c:'。',0x2e:'ー',0x00:'⏎',0x03:'゛',0x0c:'゜'}.get(b,'{%02x}'%b)
def dec(d,a,n,expand=True):
    if D is None: loaddict(d)
    out=[]
    for b in d[a:a+n]:
        if expand and b in D: out.append('['+''.join(ch(x) for x in D[b])+']')
        else: out.append(ch(b))
    return ''.join(out)
if __name__=='__main__':
    import sys
    d=open(sys.argv[1],'rb').read(); a=int(sys.argv[2],16); n=int(sys.argv[3],16)
    print(dec(d,a,n).replace('⏎','⏎\n'))
