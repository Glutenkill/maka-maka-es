"""Construye la ROM traducida de Maka Maka.
Uso: mmbuild.py rom_original.sfc dir_es salida.sfc [salida.ips]"""
import sys, os, json, glob, re
sys.path.insert(0,'/home/claude/tools')
import mmpatch, mmfont, mmenc, mmdec, mmnorm, mmextract, mmsysbuild, mmtitle
def load_es(d):
    T={}
    for fn in sorted(glob.glob(os.path.join(d,'c*.txt'))):
        for line in open(fn,encoding='utf-8'):
            line=line.rstrip('\n')
            if not line or line.startswith('#'): continue
            k,_,v=line.partition('|'); T[k.strip()]=v
    return T
def patch_default_names(rom,esdir):
    fn=os.path.join(esdir,'nombres_iniciales.txt')
    if not os.path.exists(fn): return
    for l in open(fn,encoding='utf-8'):
        l=l.rstrip('\n')
        if not l or l.startswith('#'): continue
        n,_,v=l.partition('|'); n=int(n); b=bytes(mmfont.CMAP[c] for c in v)
        assert len(b)<=8, v
        a=0x30000+0x80*n; rom[a:a+10]=b+bytes(10-len(b))
def build(romfile,esdir,out,ipsfile=None,font='/home/claude/maka/font_orig.bin',verbose=True):
    rom0=open(romfile,'rb').read()
    S=mmextract.extract(romfile)
    T=load_es(esdir)
    rom=mmpatch.expand(rom0)
    mmpatch.patch_font(rom,mmfont.build(open(font,'rb').read()))
    chunks=[]; errs=0; done=0
    for k,c in enumerate(S):
        msgs=mmnorm.normalize([bytes.fromhex(m['hex']) for m in c['msgs']])
        outm=[]
        for j,h in enumerate(msgs):
            key='c%02dm%02d'%(k,j)
            if key in T:
                try: outm.append(mmenc.encode(T[key])+b'\x00'); done+=1
                except mmenc.EncErr as e: print(key,e); errs+=1; outm.append(h)
            else: outm.append(h)
        chunks.append(b''.join(outm))
    mmpatch.patch_script_banks(rom,chunks)
    mmsysbuild.build(rom0,rom,esdir,verbose)
    patch_default_names(rom,esdir)
    # técnica por defecto (si se deja vacía): '<07>のすばらしい いちげき！！' en 0x3065F (18 bytes)
    t=b'\x07'+bytes(mmfont.CMAP[c] for c in ' ¡Supergolpe!!')+b'\x00'
    assert len(t)<=18; rom[0x3065f:0x3065f+18]=t+bytes(18-len(t))
    mmtitle.patch(rom,mmtitle.make(open('/home/claude/maka/title_blob.bin','rb').read()))
    mmpatch.fix_checksum(rom)
    open(out,'wb').write(rom)
    if ipsfile: open(ipsfile,'wb').write(mmpatch.ips(rom0,rom))
    if verbose: print('mensajes traducidos:',done,'errores:',errs,'tamaño máx chunk:',max(len(c) for c in chunks))
    return rom
if __name__=='__main__':
    build(sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4] if len(sys.argv)>4 else None)
