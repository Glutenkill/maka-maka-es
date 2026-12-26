"""Reconstruye las tablas de texto del sistema en bancos nuevos ($38+) y parchea sus cargadores."""
import sys, os
sys.path.insert(0,'/home/claude/tools')
import mmsys2, mmdec, mmnorm
from mmfont import CMAP
import re
SYSBANK0=0x38
ORDER=['skills','names','battle','items','sys','field','entry']
TOK=re.compile(r'<10:([0-9A-Fa-f]{2})>|<([0-9A-Fa-f]{2})>|⏎')
def enc_raw(s):
    """Codifica una cadena del sistema. Dentro de <01>...<02> (amarillo) el juego usa una fuente
    pequeña de 8x8 que solo tiene mayúsculas latinas en 0x40-0x5A: las letras van ahí."""
    s=s.replace('...','…'); out=bytearray(); i=0; yellow=False
    def ch_(ch):
        if yellow and ch.upper() in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ':
            out.append(0x40+'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(ch.upper())); return
        if ch not in CMAP: raise ValueError('carácter %r en %r'%(ch,s))
        out.append(CMAP[ch])
    for m in TOK.finditer(s):
        for ch in s[i:m.start()]: ch_(ch)
        g=m.group(0)
        if g=='⏎': out.append(0x0d)
        elif m.group(1): out+=bytes([0x10,int(m.group(1),16)])
        else:
            v=int(m.group(2),16); out.append(v)
            if v==1: yellow=True
            elif v==2: yellow=False
        i=m.end()
    for ch in s[i:]: ch_(ch)
    return bytes(out)
def load(fn):
    T={}
    if os.path.exists(fn):
        for l in open(fn,encoding='utf-8'):
            l=l.rstrip('\n')
            if l and not l.startswith('#'):
                k,_,v=l.partition('|'); T[k]=v
    return T
ENDS={'skills':0x3105b,'names':0x31418,'battle':0x31ea2,'items':0x346e2,'sys':0x34b46,'field':0x35e60,'entry':0x3632d}
def build(rom0,rom,esdir,verbose=True):
    mmdec.loaddict(rom0); D=mmdec.D
    for t in ORDER:
        s,mode,_,loaders=mmsys2.TABLES[t]
        L=mmsys2.split(rom0,s,mode,0,D,ENDS[t])
        if mode=='dict': L=mmnorm.normalize(L)
        T=load(os.path.join(esdir,'sys_%s.txt'%t))
        out=[]; n=0
        for k,b in enumerate(L):
            key='%s%03d'%(t,k)
            if key in T and T[key]!='=':
                out.append(enc_raw(T[key])+b'\x00'); n+=1
            else: out.append(b)
        blob=b''.join(out)
        bank=SYSBANK0+ORDER.index(t); off=(bank<<15)
        assert len(blob)<=0x8000
        rom[off:off+len(blob)]=blob
        for lb,lbase in loaders:
            assert rom[lb]==0xa9 and rom[lb+1]==0x06, (t,hex(lb))
            rom[lb+1]=bank
            assert rom[lbase]==0xa9
            rom[lbase+1]=0x00; rom[lbase+2]=0x80
        if verbose: print(t,len(L),'traducidas',n,'bytes',len(blob))
