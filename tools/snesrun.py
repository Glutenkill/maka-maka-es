"""Host libretro mínimo para automatizar un juego de SNES: botones, capturas, RAM/VRAM, estados.
Uso como módulo:  from snesrun import Emu
"""
import ctypes as C, os
from PIL import Image

CORE = os.environ.get('SNESCORE', '/home/claude/snes9x/libretro/snes9x_libretro.so')
BTN = {'B':0,'Y':1,'SELECT':2,'START':3,'UP':4,'DOWN':5,'LEFT':6,'RIGHT':7,'A':8,'X':9,'L':10,'R':11}

class GameInfo(C.Structure):
    _fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]

ENV=C.CFUNCTYPE(C.c_bool,C.c_uint,C.c_void_p)
VID=C.CFUNCTYPE(None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
AUD=C.CFUNCTYPE(None,C.c_int16,C.c_int16)
AUDB=C.CFUNCTYPE(C.c_size_t,C.c_void_p,C.c_size_t)
POLL=C.CFUNCTYPE(None)
STATE=C.CFUNCTYPE(C.c_int16,C.c_uint,C.c_uint,C.c_uint,C.c_uint)

class Emu:
    def __init__(self, rom):
        self.lib=C.CDLL(CORE); L=self.lib
        self.pressed=set(); self.frame=None; self.fmt=1
        def env(cmd,data):
            if cmd==10:  # SET_PIXEL_FORMAT
                self.fmt=C.cast(data,C.POINTER(C.c_int))[0]; return True
            if cmd in (9,31):  # system/save dir
                C.cast(data,C.POINTER(C.c_char_p))[0]=b'/tmp'; return True
            return False
        def vid(d,w,h,p):
            if d: self.frame=(C.string_at(d,p*h),w,h,p)
        self._cb=[ENV(env),VID(vid),AUD(lambda l,r:None),AUDB(lambda d,n:n),POLL(lambda:None),
                  STATE(lambda port,dev,idx,id_: 1 if port==0 and id_ in self.pressed else 0)]
        L.retro_set_environment(self._cb[0]); L.retro_init()
        L.retro_set_video_refresh(self._cb[1]); L.retro_set_audio_sample(self._cb[2])
        L.retro_set_audio_sample_batch(self._cb[3]); L.retro_set_input_poll(self._cb[4])
        L.retro_set_input_state(self._cb[5])
        self.romdata=open(rom,'rb').read(); self._buf=C.create_string_buffer(self.romdata)
        gi=GameInfo(rom.encode(),C.cast(self._buf,C.c_void_p),len(self.romdata),None)
        assert L.retro_load_game(C.byref(gi))
        L.retro_get_memory_data.restype=C.c_void_p; L.retro_get_memory_size.restype=C.c_size_t
        L.retro_serialize_size.restype=C.c_size_t

    def run(self,n=1,keys=()):
        self.pressed={BTN[k] for k in keys}
        for _ in range(n): self.lib.retro_run()
        self.pressed=set()
    def tap(self,key,hold=3,after=20):
        self.run(hold,(key,)); self.run(after)
    def mem(self,id_=2):  # 2=WRAM 3=VRAM
        p=self.lib.retro_get_memory_data(id_); n=self.lib.retro_get_memory_size(id_)
        return C.string_at(p,n) if p else b''
    def shot(self,path,scale=2):
        d,w,h,p=self.frame; im=Image.new('RGB',(w,h)); px=im.load()
        import struct
        for y in range(h):
            row=d[y*p:y*p+w*(4 if self.fmt==1 else 2)]
            for x in range(w):
                if self.fmt==1:
                    b,g,r,_=row[x*4:x*4+4]
                else:
                    v=struct.unpack_from('<H',row,x*2)[0]; r=(v>>11)<<3; g=((v>>5)&63)<<2; b=(v&31)<<3
                px[x,y]=(r,g,b)
        im.resize((w*scale,h*scale),Image.NEAREST).save(path)
    def save(self):
        n=self.lib.retro_serialize_size(); b=C.create_string_buffer(n)
        self.lib.retro_serialize(b,n); return b.raw
    def load(self,raw):
        b=C.create_string_buffer(raw,len(raw)); self.lib.retro_unserialize(b,len(raw))

def trace(emu, fn):
    """Ejecuta fn(emu) contando lecturas por byte de ROM. Devuelve bytearray de conteos."""
    n=len(emu.romdata); buf=(C.c_uint8*n)()
    emu.lib.trace_set(buf,C.c_long(n)); fn(emu); emu.lib.trace_set(None,C.c_long(0))
    return bytearray(buf)

def runs(cnt, minlen=8, maxhits=4):
    out=[];i=0;n=len(cnt)
    while i<n:
        if 0<cnt[i]<=maxhits:
            j=i
            while j<n and 0<cnt[j]<=maxhits: j+=1
            if j-i>=minlen: out.append((i,j))
            i=j
        else: i+=1
    return out

def seqtrace(emu, fn, maxn=2_000_000):
    """Como trace() pero devuelve la lista ordenada de offsets leídos (bit31 = lectura de 16 bits)."""
    n=len(emu.romdata); buf=(C.c_uint8*n)(); seq=(C.c_uint32*maxn)()
    emu.lib.trace_set(buf,C.c_long(n)); emu.lib.seq_set.restype=C.c_long
    emu.lib.seq_set(seq,C.c_long(maxn)); fn(emu)
    cnt=emu.lib.seq_set(None,C.c_long(0)); emu.lib.trace_set(None,C.c_long(0))
    return list(seq[:cnt])

def ppu(emu):
    """Modo BG, y por cada BG: (SCBase, NameBase, SCSize, BGSize) en palabras; TM/TS. (Requiere núcleo con ppu_info)"""
    o=(C.c_int*20)(); emu.lib.ppu_info(o)
    return {'mode':o[0],'bg':[tuple(o[1+i*4:5+i*4]) for i in range(4)],'TM':o[17],'TS':o[18]}

def seqreads(raw):
    """Filtra la salida de seqtrace: devuelve solo offsets de ROM leídos (quita registros de DMA)."""
    out=[]; i=0; n=len(raw)
    while i<n:
        x=raw[i]
        if x==0xFFFFFFFF: i+=4; continue
        out.append(x&0x7fffffff); i+=1
    return out

def poke(emu, id_, off, data):
    """Escribe bytes en la memoria del núcleo (2=WRAM, 3=VRAM)."""
    p=emu.lib.retro_get_memory_data(id_)
    C.memmove(p+off, data, len(data))

def seqtrace_pc(emu, fn, maxn=4_000_000):
    """Como seqtrace pero devuelve lista de (offset_rom, pc) de cada lectura de ROM."""
    emu.lib.seq_pc(1)
    raw=seqtrace(emu,fn,maxn)
    emu.lib.seq_pc(0)
    out=[]; i=0; n=len(raw)
    while i<n:
        x=raw[i]
        if x==0xFFFFFFFF: i+=4; continue
        pc=raw[i+1]&0xffffff if i+1<n and (raw[i+1]>>24)==0xFE else None
        out.append((x&0x7fffffff,pc)); i+=2 if pc is not None else 1
    return out
