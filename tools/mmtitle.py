"""Pantalla de título de Maka Maka: el bloque gráfico+mapa del título (descomprimido en $7F:0014, 8 KB)
se copia sin comprimir desde $20:C000 (en vez de descomprimir $19:F1C4, llamada en $05:809C) y se añade el crédito."""
import struct
GL={
'D':["777777..","7.....7.","7.....7.","7.....7.","7.....7.","7.....7.","777777..","........"],
'C':["..77777.",".7......","7.......","7.......","7.......",".7......","..77777.","........"],
'I':["..777...","...7....","...7....","...7....","...7....","...7....","..777...","........"],
':':["........","...77...","...77...","........","...77...","...77...","........","........"],
'G':["..77777.",".7......","7.......","7...777.","7.....7.",".7....7.","..7777..","........"],
'L':["7.......","7.......","7.......","7.......","7.......","7.......","7777777.","........"],
'E':["7777777.","7.......","7.......","777777..","7.......","7.......","7777777.","........"],
'K':["7....7..","7...7...","7..7....","777.....","7..7....","7...7...","7....7..","........"],
'Ó':["....7...","..777...",".7...7..","7.....7.","7.....7.",".7...7..","..777...","........"],
}
EXIST={'P':0x48,'U':0x49,'S':0x4a,'H':0x4b,'T':0x4c,'A':0x4d,'R':0x4e,'B':0x58,'O':0x5a,'N':0x5b,'!':0x1a,' ':0}
def tile_bytes(rows):
    d=bytearray(32)
    for y,r in enumerate(rows):
        for x,c in enumerate(r):
            if c!='.':
                v=int(c,16)
                for k in range(4):
                    if (v>>k)&1: d[(16 if k>=2 else 0)+y*2+(k&1)]|=0x80>>x
    return bytes(d)
def make(blob,text='TRADUCCIÓN: GLUTENKILL',row=21,free0=160):
    b=bytearray(blob); m=dict(EXIST); t=free0
    for ch in text:
        if ch not in m:
            b[t*32:t*32+32]=tile_bytes(GL[ch]); m[ch]=t; t+=1
    col=(32-len(text))//2
    for i,ch in enumerate(text):
        struct.pack_into('<H',b,0x1800+row*64+(col+i)*2,m[ch])
    return bytes(b)
def patch(rom,blob):
    off=0x104000   # $20:C000
    rom[off:off+len(blob)]=blob
    code=bytes([0x8b,0x08,0xc2,0x30,0xa2,0x00,0xc0,0xa0,0x14,0x00,0xa9,0xff,0x1f,0x54,0x7f,0x20,
                0xa9,0x00,0x20,0x8d,0xb5,0x0f,0x85,0x06,0xa5,0x04,0x85,0x02,0xa9,0x14,0x00,0x85,0x04,
                0x22,0x64,0xa7,0x04,0x28,0xab,0x6b])
    roff=0x107F40   # $20:FF40
    rom[roff:roff+len(code)]=code
    assert rom[0x2809c:0x280a0]==bytes([0x22,0xc2,0x94,0x00])
    rom[0x2809c:0x280a0]=bytes([0x22,0x40,0xff,0x20])
