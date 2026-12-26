"""Crea un parche IPS (admite ROM ampliada hasta 16 MB). Uso: mkips.py original modificada salida.ips"""
import sys
a=open(sys.argv[1],'rb').read(); b=open(sys.argv[2],'rb').read()
out=bytearray(b'PATCH'); i=0; n=len(b)
while i<n:
    if i<len(a) and a[i]==b[i]: i+=1; continue
    j=i
    while j<n and (j>=len(a) or a[j]!=b[j] or (j+1<n and (j+1>=len(a) or a[j+1]!=b[j+1]))) and j-i<0xffff: j+=1
    if i==0x454f46: i-=1
    out+=i.to_bytes(3,'big')+(j-i).to_bytes(2,'big')+b[i:j]; i=j
out+=b'EOF'
if len(b)>len(a): out+=len(b).to_bytes(3,'big')
open(sys.argv[3],'wb').write(out); print(len(out))
