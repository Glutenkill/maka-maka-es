"""Cadenas del sistema de Maka Maka (banco $06): lista cadenas terminadas en 00 y busca punteros a ellas."""
import sys, re, struct
sys.path.insert(0,'/home/claude/tools'); import mmja, mmdec
def strings(d,lo,hi):
    out=[]; i=lo
    while i<hi:
        j=d.index(b'\x00',i,hi+200) if b'\x00' in d[i:hi+200] else hi
        out.append((i,j)); i=j+1
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); mmdec.loaddict(d)
    lo=int(sys.argv[2],16); hi=int(sys.argv[3],16)
    bank=lo>>15
    for a,b in strings(d,lo,hi):
        p=0x8000|(a&0x7fff); pat=struct.pack('<H',p)
        refs=[m.start() for m in re.finditer(re.escape(pat),d[bank<<15:(bank+1)<<15])]
        refs=[hex((bank<<15)+r) for r in refs][:4]
        print(hex(a),b-a,mmja.readable(d[a:b],mmdec.D),refs)
