"""Codificador del castellano para Maka Maka.
Entrada: texto con etiquetas <XX> (byte de control), <10:XX> (retrato), '⏎' = salto de línea forzado,
'|' = salto de caja (la caja tiene 3 líneas). Ajuste automático a 26 columnas; si el mensaje contiene «
o empieza por espacio, las líneas siguientes llevan 1 espacio de sangría."""
import re, sys
sys.path.insert(0,'/home/claude/tools')
from mmfont import CMAP
W=26
NAMEW={0x07:5,0x08:5,0x09:9}
TOK=re.compile(r'<10:([0-9A-Fa-f]{2})>|<([0-9A-Fa-f]{2})>|\||⏎')
class EncErr(Exception): pass
def tokens(s):
    out=[]; i=0
    for m in TOK.finditer(s):
        for ch in s[i:m.start()]: out.append(('c',ch,1))
        g=m.group(0)
        if g=='|': out.append(('page',))
        elif g=='⏎': out.append(('nl',))
        elif m.group(1): out.append(('b',bytes([0x10,int(m.group(1),16)]),0))
        else:
            v=int(m.group(2),16); out.append(('b',bytes([v]),NAMEW.get(v,0)))
        i=m.end()
    for ch in s[i:]: out.append(('c',ch,1))
    return out
def layout(s,width=W):
    """Devuelve lista de líneas (listas de tokens) y marcas 'PAGE'."""
    s=s.replace('...','…')
    indent=1 if ('«' in s or s.startswith(' ')) else 0
    items=[[]]; col=0; word=[]; ww=0
    def newline(force_page=False):
        nonlocal col
        while items[-1] and items[-1][-1][:2]==('c',' '): items[-1].pop()
        if force_page: items.append('PAGE')
        items.append([]); col=0
        if indent: items[-1].append(('c',' ',1)); col=1
    def flush():
        nonlocal word,ww,col
        if not word: return
        if col+ww>width and col>indent: newline()
        items[-1].extend(word); col+=ww; word=[]; ww=0
    skipsp=False
    for t in tokens(s):
        if t[0]=='page': flush(); newline(True); skipsp=bool(indent); continue
        if t[0]=='nl': flush(); newline(); skipsp=bool(indent); continue
        if skipsp and t[0]=='c' and t[1]==' ': skipsp=False; continue
        skipsp=False
        if t[0]=='c' and t[1]==' ':
            flush()
            if col<width and col>0: items[-1].append(t); col+=1
            elif col==0: items[-1].append(t); col+=1
            continue
        word.append(t); ww+=t[2]
    flush()
    while items[-1]==[] or (indent and items[-1]==[('c',' ',1)]):
        if len(items)==1: break
        items.pop()
        if items and items[-1]=='PAGE': items.pop()
    return items
def encode(s,width=W,check=True):
    items=layout(s,width); out=bytearray(); n=0; extra=0
    for it in items:
        if it=='PAGE': extra=(3-n%3)%3; continue
        if n>0 or extra: out+=b'\x0d'*(1+extra) if n>0 else b''
        n+=extra+ (1 if n>0 or True else 0) if False else 0
        extra=0
        # contar líneas: recalcular desde out
        for t in it:
            if t[0]=='c':
                if t[1] not in CMAP: raise EncErr('carácter no soportado %r en %r'%(t[1],s))
                out.append(CMAP[t[1]])
            else: out+=t[1]
        n=out.count(0x0d)+1
        w=sum(t[2] for t in it)
        if check and w>width: raise EncErr('línea demasiado larga (%d): %r'%(w,s))
    return bytes(out)
def preview(s,width=W):
    items=layout(s,width); lines=[]; n=0; extra=0
    for it in items:
        if it=='PAGE': extra=(3-len(lines)%3)%3; continue
        lines+=['']*extra; extra=0
        lines.append(''.join(t[1] if t[0]=='c' else ('{%s}'%t[1].hex()) for t in it))
    return lines
