"""Convierte los mensajes de Maka Maka a japonés legible (para traducir).
Controles como <XX>; <10:XX> retrato; ⏎ = salto de línea (0x0D)."""
import sys, json
sys.path.insert(0,'/home/claude/tools'); import mmdec
H='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん'
K='アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン'
SMALLH={0x8e:'ぁ',0x8f:'っ',0x90:'ゃ',0x91:'ゅ',0x92:'ょ'}
SMALLK={0xce:'ァ',0xcf:'ッ',0xd0:'ャ',0xd1:'ュ',0xd2:'ョ',0xd3:'ィ',0xd4:'ェ',0xd5:'ォ'}
PUN={0x20:'　',0x21:'！',0x22:'？',0x23:'※',0x24:'『',0x25:'』',0x26:'「',0x27:'」',0x28:'♥',0x29:'：',0x2a:'▼',0x2b:'、',0x2c:'。',0x2d:'～',0x2e:'ー',0x2f:'／',0x30:'▶',0x31:'・',0x32:'．',0x33:'Ⅰ',0x34:'Ⅱ',0x35:'Ⅴ'}
KAN='東西南北魔谷山前世国男女村町城武器防具道小物総統'
def dak(c,hand=False):
    import unicodedata
    comb='\u309a' if hand else '\u3099'
    s=unicodedata.normalize('NFC',c+comb)
    return s if len(s)==1 else c+('゜' if hand else '゛')
def readable(h,D):
    e=b''.join(D.get(b,bytes([b])) for b in h)
    out=[]; i=0; pend=None
    while i<len(e):
        b=e[i]; i+=1
        if b==0x03: pend='d'; continue
        if b==0x0c: pend='h'; continue
        if 0x60<=b<0x60+len(H): c=H[b-0x60]
        elif 0xa0<=b<0xa0+len(K): c=K[b-0xa0]
        elif b in SMALLH: c=SMALLH[b]
        elif b in SMALLK: c=SMALLK[b]
        elif b in PUN: c=PUN[b]
        elif 0x36<=b<=0x3f: c=str(b-0x36)
        elif 0xe0<=b<=0xf7: c=KAN[b-0xe0]
        elif b==0x0d: c='⏎'
        elif b==0x00: c=''
        elif b==0x10: c='<10:%02X>'%e[i]; i+=1
        else: c='<%02X>'%b
        if pend and len(c)==1: c=dak(c,pend=='h')
        pend=None; out.append(c)
    return ''.join(out)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); mmdec.loaddict(d)
    S=json.load(open(sys.argv[2])); import mmnorm
    outdir=sys.argv[3]
    import os; os.makedirs(outdir,exist_ok=True)
    for k,c in enumerate(S):
        msgs=mmnorm.normalize([bytes.fromhex(m['hex']) for m in c['msgs']])
        with open(f'{outdir}/c{k:02d}.txt','w') as f:
            for j,h in enumerate(msgs):
                f.write(f'c{k:02d}m{j:02d}|{readable(h,mmdec.D)}\n')
