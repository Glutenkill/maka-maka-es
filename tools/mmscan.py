"""Busca cadenas de texto (kana) fuera del guion principal. Uso: mmscan.py rom [minlen]"""
import sys
sys.path.insert(0,'/home/claude/tools'); import mmdec
d=open(sys.argv[1],'rb').read(); minlen=int(sys.argv[2]) if len(sys.argv)>2 else 4
def iskana(b): return 0x60<=b<=0x92 or 0xa0<=b<=0xd5 or b in (0x03,0x0c,0x2e,0x20,0x31)
i=0; out=[]
while i<len(d):
    if 0x60000<=i<0x70000: i=0x70000; continue
    j=i
    while j<len(d) and iskana(d[j]): j+=1
    n=sum(1 for b in d[i:j] if 0x60<=b<=0xd5)
    if n>=minlen: out.append((i,j)); i=j
    else: i=j+1 if j==i else j
for a,b in out: print(hex(a),hex(b),mmdec.dec(d,a,b-a,False))
