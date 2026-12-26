import re,sys
W={'07':5,'08':5,'09':5}
def width(line):
    line=line.replace('...','…'); n=0; i=0
    for m in re.finditer(r'<10:..>|<(..)>|.',line):
        g=m.group(0)
        if g.startswith('<10:'): continue
        if m.group(1): n+=W.get(m.group(1),1 if int(m.group(1),16)>=0x40 else 0)
        else: n+=1
    return n
if __name__=='__main__':
    lim=int(sys.argv[2])
    for l in open(sys.argv[1]):
        k,_,v=l.rstrip('\n').partition('|')
        for part in v.split('⏎'):
            if width(part)>lim: print(k,width(part),part)
