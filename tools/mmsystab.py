"""Tablas de cadenas del sistema (banco $06) de Maka Maka: extracción por índice (se cuentan terminadores 00/15/DB)."""
import sys, json
sys.path.insert(0,'/home/claude/tools'); import mmja, mmdec
# (nombre, offset ROM, offset fin aprox)
TABLES=[('skills',0x308f5,0x3105b),('t905b',0x3105b,0x31418),('t9418',0x31418,0x33df2),
        ('items',0x33df2,0x346e2),('sys',0x346e2,0x34b46),('tcb46',0x34b46,0x35e62),('tde62',0x35e62,0x36200)]
def split(d,s,e):
    mmdec.loaddict(d); D=mmdec.D; out=[]; i=s; st=s
    while i<e:
        if 0 in D.get(d[i],bytes([d[i]])): out.append((st,i+1)); st=i+1
        i+=1
    return out
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); mmdec.loaddict(d)
    which=sys.argv[2]
    for name,s,e in TABLES:
        if name!=which: continue
        for k,(a,b) in enumerate(split(d,s,e)):
            print('%s%03d|%s|%s'%(name,k,hex(a),mmja.readable(d[a:b],mmdec.D)))
