"""Búsqueda relativa de texto kana en una ROM. Uso: relsearch.py rom 'かな'"""
import sys
G='あいうえおかきくけこさしすせそたちつてとなにぬねのはひふへほまみむめもやゆよらりるれろわをん'
G2='ぁあぃいぅうぇえぉおかがきぎくぐけげこごさざしじすずせぜそぞただちぢっつづてでとどなにぬねのはばぱひびぴふぶぷへべぺほぼぽまみむめもゃやゅゆょよらりるれろゎわゐゑをん'
def search(d,word,order,step=1):
    idx=[order.index(c) for c in word]; diffs=[b-a for a,b in zip(idx,idx[1:])]
    res=[]
    L=len(word)
    for i in range(0,len(d)-L*step):
        ok=True
        for k,df in enumerate(diffs):
            if (d[i+(k+1)*step]-d[i+k*step])&0xff != df&0xff: ok=False;break
        if ok: res.append((i,d[i]-idx[0]))
    return res
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); w=sys.argv[2]
    for name,o in (('gojuon',G),('unicode',G2)):
        for st in (1,2):
            r=search(d,w,o,st)
            if r and len(r)<50: print(name,st,[(hex(a),b&0xff) for a,b in r])
