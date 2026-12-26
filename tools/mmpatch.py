"""Parches de motor para Maka Maka (SFC):
 - ROM ampliada a 2 MB
 - fuente sin comprimir en $20:8000 (16 KB) copiada a $7F:0014 en vez de descomprimir
 - diccionario reubicado a $20:C000 (tabla código,puntero16 terminada en 0)
 - cada chunk de guion (64 mensajes) en su propio banco: chunk k -> banco $21+k, empieza en $8000
"""
import struct
FONT_OFF=0x100000          # $20:8000
DICT_OFF=0x104000          # $20:C000
ROUT_OFF=0x107F00          # $20:FF00 rutina de copia de fuente
SCRIPT_BANK0=0x21
def snes2off(bank,addr): return (bank<<15)|(addr&0x7fff)

def expand(rom):
    rom=bytearray(rom)+bytes(0x200000-len(rom))
    rom[0x7fd7]=0x0b
    return rom

def patch_font(rom,font16k):
    assert len(font16k)==0x4000
    rom[FONT_OFF:FONT_OFF+0x4000]=font16k
    # rutina en $20:FF00
    code=bytes([
        0x8b,                   # PHB
        0x08,                   # PHP
        0xc2,0x30,              # REP #$30
        0xa2,0x00,0x80,         # LDX #$8000
        0xa0,0x14,0x00,         # LDY #$0014
        0xa9,0xff,0x3f,         # LDA #$3FFF
        0x54,0x7f,0x20,         # MVN $7F,$20
        0xa9,0x00,0x40,         # LDA #$4000
        0x8d,0xb5,0x0f,         # STA $0FB5
        0x85,0x06,              # STA $06   (tamaño)
        0xa5,0x04,              # LDA $04   (destino VRAM)
        0x85,0x02,              # STA $02
        0xa9,0x14,0x00,         # LDA #$0014
        0x85,0x04,              # STA $04   (origen en $7F)
        0x22,0x64,0xa7,0x04,    # JSL $04A764 (DMA a VRAM)
        0x28,                   # PLP
        0xab,                   # PLB
        0x6b])                  # RTL
    rom[ROUT_OFF:ROUT_OFF+len(code)]=code
    # en $04:A84B la llamada JSL $0094C2 está en 0x2285C
    assert rom[0x2285c:0x22860]==bytes([0x22,0xc2,0x94,0x00])
    rom[0x2285c:0x22860]=bytes([0x22,0x00,0xff,0x20])

def patch_dict(rom,entries,allow_term=False):
    """entries: lista de (código, bytes). Tabla en $20:C000 + datos (longitud+bytes)."""
    n=len(entries); tbl=bytearray(); data=bytearray()
    dpos=0xc000+3*n+1
    for c,b in entries:
        assert 0<len(b)<256 and c!=0 and (allow_term or c not in (0x15,0xdb))
        tbl+=bytes([c])+struct.pack('<H',dpos+len(data)); data+=bytes([len(b)])+b
    tbl+=b'\x00'
    blob=tbl+data; assert len(blob)<=0x3f00
    rom[DICT_OFF:DICT_OFF+len(blob)]=blob
    assert rom[0x23332:0x23339]==bytes([0xa9,0x04,0x48,0xab,0xa0,0x5f,0xb3])
    rom[0x23332:0x23339]=bytes([0xa9,0x20,0x48,0xab,0xa0,0x00,0xc0])
    # lectura de los bytes de la entrada (DB fijo a $04 en $04:B258)
    assert rom[0x23258:0x2325a]==bytes([0xa9,0x04]); rom[0x23259]=0x20
    return len(blob)

def patch_script_banks(rom,chunks):
    """chunks: lista de 23 bytes (64 mensajes concatenados cada uno)."""
    for k,b in enumerate(chunks):
        assert len(b)<=0x8000, (k,len(b))
        off=snes2off(SCRIPT_BANK0+k,0x8000); rom[off:off+0x8000]=b+bytes(0x8000-len(b))
    new=bytes([0xe2,0x20, 0x18, 0x69,SCRIPT_BANK0, 0x85,0x06, 0x48, 0xab, 0xc2,0x20, 0x68,
               0xa9,0x00,0x80, 0x85,0x18, 0xa5,0xd2, 0x29,0x3f,0x00, 0xaa, 0x4c,0x6e,0x87])
    a=0x872c; assert rom[a:a+4]==bytes([0xe2,0x20,0xc9,0x0a])
    rom[a:a+len(new)]=new

def fix_checksum(rom):
    """Recalcula la suma de comprobación de la cabecera LoROM."""
    rom[0x7fdc:0x7fe0]=b'\xff\xff\x00\x00'
    c=sum(rom)&0xffff
    rom[0x7fde]=c&0xff; rom[0x7fdf]=c>>8; x=c^0xffff; rom[0x7fdc]=x&0xff; rom[0x7fdd]=x>>8

def ips(orig,new):
    out=bytearray(b'PATCH'); i=0; n=len(new)
    o=orig+bytes(max(0,n-len(orig)))
    while i<n:
        if new[i]!=o[i]:
            j=i
            while j<n and j-i<0xffff and (new[j]!=o[j] or (j+1<n and new[j+1]!=o[j+1]) ):
                j+=1
            if i==0x454f46: i-=1
            out+=struct.pack('>I',i)[1:]+struct.pack('>H',j-i)+new[i:j]; i=j
        else: i+=1
    out+=b'EOF'
    if n>len(orig): out+=struct.pack('>I',n)[1:]
    return bytes(out)
