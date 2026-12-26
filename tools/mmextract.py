"""Extrae el guion de Maka Maka (bancos $0C y $0D) a JSON: chunks -> mensajes (bytes crudos, en hex) + texto legible."""
import sys, json, struct
sys.path.insert(0,'/home/claude/tools')
import mmdec
BANKS=((0x60000,10),(0x68000,13))
def split_msgs(d,s,e):
    """Separa mensajes; el terminador es el 00 tras expandir el diccionario. Devuelve lista de (inicio,fin) y fin real."""
    mmdec.loaddict(d); D=mmdec.D
    msgs=[]; i=s; st=s
    while i<e:
        b=d[i]
        if len(msgs)>=64: break   # cada chunk tiene 64 mensajes
        exp=D.get(b,bytes([b]))
        if 0 in exp:
            msgs.append((st,i+1)); st=i+1
        i+=1
    if len(msgs)>=64: i=st
    return msgs,i
def extract(rom):
    d=open(rom,'rb').read(); out=[]
    for bank,n in BANKS:
        ptr=struct.unpack_from('<%dH'%n,d,bank)
        for k,p in enumerate(ptr):
            s=bank+p-0x8000; e=bank+ptr[k+1]-0x8000 if k+1<n else bank+0x8000
            msgs,end=split_msgs(d,s,e)
            out.append({'bank':bank>>15,'chunk':k,'start':s,'end_text':end,'end':e,
                        'msgs':[{'hex':d[a:b].hex(),'ja':mmdec.dec(d,a,b-a)} for a,b in msgs]})
    return out
if __name__=='__main__':
    o=extract(sys.argv[1]); json.dump(o,open(sys.argv[2],'w'),ensure_ascii=False,indent=0)
    for c in o: print(c['bank'],c['chunk'],hex(c['start']),hex(c['end_text']),hex(c['end']),len(c['msgs']),'restos',c['end']-c['end_text'])
    print('total',sum(len(c['msgs']) for c in o))
