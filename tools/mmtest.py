"""Arnés de pruebas de Maka Maka sin estados guardados (los estados de snes9x no son fiables aquí):
arranca desde cero y repite una secuencia de botones determinista."""
import sys; sys.path.insert(0,'/home/claude/tools')
from snesrun import Emu
from PIL import Image
def new(rom):
    e=Emu(rom); e.lib.retro_set_controller_port_device(0,1); return e
def k(e,key,h=6,a=40): e.run(h,(key,)); e.run(a)
def to_intro(e):
    """Desde el encendido hasta justo antes del primer diálogo (trono de Makamaka)."""
    e.run(600); e.run(30,('START',)); e.run(90)        # menú de partidas
    for i in range(16): k(e,'A',6,60)                  # partida 1 -> nombre protagonista (5 letras)
    k(e,'UP'); k(e,'LEFT'); k(e,'A',a=120)             # fin
    for i in range(13): k(e,'A',a=90)                  # resto de nombres vacíos
    k(e,'DOWN'); k(e,'A'); k(e,'UP'); k(e,'A',a=150)   # 'nombre del jugador': una letra y fin
    for i in range(15): k(e,'A',a=100)
def sheet(ims,out,cols=4):
    S=Image.new('RGB',(256*cols,224*((len(ims)+cols-1)//cols)))
    for i,im in enumerate(ims): S.paste(im,((i%cols)*256,(i//cols)*224))
    S.save(out)
def grab(e):
    e.shot('/tmp/_g.png',1); return Image.open('/tmp/_g.png').resize((256,224))

import struct
from snesrun import ppu
def box_open(e):
    if not (ppu(e)['TM']&2): return False
    v=e.mem(3); t=struct.unpack_from("<H",v,0xf800+18*64+2*2)[0]
    if (t&0x3ff)!=0x1f4: return False
    row=struct.unpack_from("<26H",v,0xf800+19*64+3*2)
    return any((x&0x3ff)!=0x1f3 for x in row)
def textmap(e):
    v=e.mem(3); return v[0xf800+19*64:0xf800+25*64]
def until_box(e,maxf=3000,press_every=100):
    f=0
    while f<maxf:
        if box_open(e): return True
        e.run(10); f+=10
        if f%press_every==0: e.run(4,('A',))
    return False
def settle(e,maxf=1500):
    """Espera a que el texto de la caja deje de cambiar."""
    last=None; same=0; f=0
    while f<maxf:
        e.run(10); f+=10; t=textmap(e)
        if t==last: same+=1
        else: same=0; last=t
        if same>=4: return True
    return False
def next_msg(e):
    """Pulsa A y espera a la siguiente caja de texto asentada."""
    old=textmap(e); e.run(4,('A',)); f=0
    while f<2000:
        e.run(10); f+=10
        if box_open(e) and textmap(e)!=old: break
        if f%150==0: e.run(4,('A',))
    settle(e)
def to_first_dialog(e):
    e.run(600); e.run(30,('START',)); e.run(90)
    for i in range(16): k(e,'A',6,60)
    k(e,'UP'); k(e,'LEFT'); k(e,'A',a=120)
    for i in range(13): k(e,'A',a=90)
    k(e,'DOWN'); k(e,'A'); k(e,'UP'); k(e,'A',a=150)
    ok=until_box(e); settle(e); return ok
