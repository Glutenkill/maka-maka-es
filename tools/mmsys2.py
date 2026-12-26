"""Extrae las tablas de texto del sistema de Maka Maka a ja/sys_<tabla>.txt.
Tablas por índice: 'dict' = terminador 00 contando tokens 15/DB (rutina $01:A1BE); 'raw' = solo 00."""
import sys, os
sys.path.insert(0,'/home/claude/tools'); import mmja, mmdec
# nombre: (offset, modo, nº de cadenas, cargadores [(off_LDA_banco, off_LDA_base)])
TABLES={
 'skills':(0x308f5,'dict',None,[(0xac3b,0xac47)]),
 'names': (0x3105b,'raw', None,[(0xe521,0xe52b)]),
 'battle':(0x31418,'raw', None,[(0xe4a8,0xe4b2)]),
 'items': (0x33df2,'dict',None,[(0x9aca,0x9ad2)]),
 'sys':   (0x346e2,'dict',None,[(0xa195,0xa19f)]),
 'field': (0x34b46,'dict',None,[(0x8eb5,0x8ebd)]),
 'entry': (0x35e62,'dict',None,[(0x28db7,0x28dc1)]),
}
def split(d,s,mode,n,D,end=None):
    out=[]; i=s; st=s
    while (len(out)<n) if n else (i<end):
        b=d[i]
        if (mode=='raw' and b==0) or (mode=='dict' and 0 in D.get(b,bytes([b]))):
            out.append(d[st:i+1]); st=i+1
        i+=1
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); mmdec.loaddict(d)
    name=sys.argv[2]; arg=sys.argv[3]; out=sys.argv[4] if len(sys.argv)>4 else None
    s,mode,_,_=TABLES[name]
    if arg.startswith('0x'): L=split(d,s,mode,0,mmdec.D,int(arg,16))
    else: L=split(d,s,mode,int(arg),mmdec.D)
    pos=s; lines=[]
    for k,b in enumerate(L):
        lines.append('%s%03d|%s'%(name,k,mmja.readable(b,mmdec.D))); pos+=len(b)
    print('fin',hex(pos))
    if out: open(out,'w').write('\n'.join(lines)+'\n')
    else: print('\n'.join(lines))
