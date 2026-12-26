"""Desensamblador 65816 mínimo. Uso: dis65816.py rom offset_hex n_bytes [m=1] [x=1]  (LoROM)"""
import sys
OPS={}
def op(c,m,mode): OPS[c]=(m,mode)
tbl="""00 BRK imm8|01 ORA (dp,X)|02 COP imm8|03 ORA sr,S|04 TSB dp|05 ORA dp|06 ASL dp|07 ORA [dp]|08 PHP imp|09 ORA immM|0A ASL acc|0B PHD imp|0C TSB abs|0D ORA abs|0E ASL abs|0F ORA long
10 BPL rel|11 ORA (dp),Y|12 ORA (dp)|13 ORA (sr,S),Y|14 TRB dp|15 ORA dp,X|16 ASL dp,X|17 ORA [dp],Y|18 CLC imp|19 ORA abs,Y|1A INC acc|1B TCS imp|1C TRB abs|1D ORA abs,X|1E ASL abs,X|1F ORA long,X
20 JSR abs|21 AND (dp,X)|22 JSL long|23 AND sr,S|24 BIT dp|25 AND dp|26 ROL dp|27 AND [dp]|28 PLP imp|29 AND immM|2A ROL acc|2B PLD imp|2C BIT abs|2D AND abs|2E ROL abs|2F AND long
30 BMI rel|31 AND (dp),Y|32 AND (dp)|33 AND (sr,S),Y|34 BIT dp,X|35 AND dp,X|36 ROL dp,X|37 AND [dp],Y|38 SEC imp|39 AND abs,Y|3A DEC acc|3B TSC imp|3C BIT abs,X|3D AND abs,X|3E ROL abs,X|3F AND long,X
40 RTI imp|41 EOR (dp,X)|42 WDM imm8|43 EOR sr,S|44 MVP mv|45 EOR dp|46 LSR dp|47 EOR [dp]|48 PHA imp|49 EOR immM|4A LSR acc|4B PHK imp|4C JMP abs|4D EOR abs|4E LSR abs|4F EOR long
50 BVC rel|51 EOR (dp),Y|52 EOR (dp)|53 EOR (sr,S),Y|54 MVN mv|55 EOR dp,X|56 LSR dp,X|57 EOR [dp],Y|58 CLI imp|59 EOR abs,Y|5A PHY imp|5B TCD imp|5C JML long|5D EOR abs,X|5E LSR abs,X|5F EOR long,X
60 RTS imp|61 ADC (dp,X)|62 PER rel16|63 ADC sr,S|64 STZ dp|65 ADC dp|66 ROR dp|67 ADC [dp]|68 PLA imp|69 ADC immM|6A ROR acc|6B RTL imp|6C JMP (abs)|6D ADC abs|6E ROR abs|6F ADC long
70 BVS rel|71 ADC (dp),Y|72 ADC (dp)|73 ADC (sr,S),Y|74 STZ dp,X|75 ADC dp,X|76 ROR dp,X|77 ADC [dp],Y|78 SEI imp|79 ADC abs,Y|7A PLY imp|7B TDC imp|7C JMP (abs,X)|7D ADC abs,X|7E ROR abs,X|7F ADC long,X
80 BRA rel|81 STA (dp,X)|82 BRL rel16|83 STA sr,S|84 STY dp|85 STA dp|86 STX dp|87 STA [dp]|88 DEY imp|89 BIT immM|8A TXA imp|8B PHB imp|8C STY abs|8D STA abs|8E STX abs|8F STA long
90 BCC rel|91 STA (dp),Y|92 STA (dp)|93 STA (sr,S),Y|94 STY dp,X|95 STA dp,X|96 STX dp,Y|97 STA [dp],Y|98 TYA imp|99 STA abs,Y|9A TXS imp|9B TXY imp|9C STZ abs|9D STA abs,X|9E STZ abs,X|9F STA long,X
A0 LDY immX|A1 LDA (dp,X)|A2 LDX immX|A3 LDA sr,S|A4 LDY dp|A5 LDA dp|A6 LDX dp|A7 LDA [dp]|A8 TAY imp|A9 LDA immM|AA TAX imp|AB PLB imp|AC LDY abs|AD LDA abs|AE LDX abs|AF LDA long
B0 BCS rel|B1 LDA (dp),Y|B2 LDA (dp)|B3 LDA (sr,S),Y|B4 LDY dp,X|B5 LDA dp,X|B6 LDX dp,Y|B7 LDA [dp],Y|B8 CLV imp|B9 LDA abs,Y|BA TSX imp|BB TYX imp|BC LDY abs,X|BD LDA abs,X|BE LDX abs,Y|BF LDA long,X
C0 CPY immX|C1 CMP (dp,X)|C2 REP imm8|C3 CMP sr,S|C4 CPY dp|C5 CMP dp|C6 DEC dp|C7 CMP [dp]|C8 INY imp|C9 CMP immM|CA DEX imp|CB WAI imp|CC CPY abs|CD CMP abs|CE DEC abs|CF CMP long
D0 BNE rel|D1 CMP (dp),Y|D2 CMP (dp)|D3 CMP (sr,S),Y|D4 PEI dp|D5 CMP dp,X|D6 DEC dp,X|D7 CMP [dp],Y|D8 CLD imp|D9 CMP abs,Y|DA PHX imp|DB STP imp|DC JML [abs]|DD CMP abs,X|DE DEC abs,X|DF CMP long,X
E0 CPX immX|E1 SBC (dp,X)|E2 SEP imm8|E3 SBC sr,S|E4 CPX dp|E5 SBC dp|E6 INC dp|E7 SBC [dp]|E8 INX imp|E9 SBC immM|EA NOP imp|EB XBA imp|EC CPX abs|ED SBC abs|EE INC abs|EF SBC long
F0 BEQ rel|F1 SBC (dp),Y|F2 SBC (dp)|F3 SBC (sr,S),Y|F4 PEA abs|F5 SBC dp,X|F6 INC dp,X|F7 SBC [dp],Y|F8 SED imp|F9 SBC abs,Y|FA PLX imp|FB XCE imp|FC JSR (abs,X)|FD SBC abs,X|FE INC abs,X|FF SBC long,X"""
for line in tbl.split('\n'):
    for it in line.split('|'):
        c,mn,mo=it.split(' ',2); OPS[int(c,16)]=(mn,mo)
def size(mo,m,x):
    if mo in('imp','acc'):return 1
    if mo=='immM':return 2 if m else 3
    if mo=='immX':return 2 if x else 3
    if mo in('abs','abs,X','abs,Y','(abs)','(abs,X)','[abs]','rel16','mv'):return 3
    if mo in('long','long,X'):return 4
    return 2
def lo2snes(o): return ((o>>15)<<16)|0x8000|(o&0x7fff)
def dis(d,off,n,m=1,x=1):
    end=off+n; out=[]
    while off<end:
        c=d[off]; mn,mo=OPS[c]; s=size(mo,m,x); a=d[off+1:off+s]
        v=int.from_bytes(a,'little') if a else 0
        pc=lo2snes(off)
        if mo=='rel': t=(pc+2+((v^0x80)-0x80))&0xffff; arg='$%04X'%t
        elif mo=='rel16': t=(pc+3+((v^0x8000)-0x8000))&0xffff; arg='$%04X'%t
        elif mo=='mv': arg='$%02X,$%02X'%(a[1],a[0])
        elif mo in('imp',): arg=''
        elif mo=='acc': arg='A'
        elif mo.startswith('imm'): arg='#$%0*X'%((s-1)*2,v)
        else:
            w=(s-1)*2; arg=mo.replace('long','$%0*X'%(w,v)).replace('abs','$%0*X'%(w,v)).replace('dp','$%02X'%v).replace('sr','$%02X'%v)
        if mn=='REP': m=0 if v&0x20 else m; x=0 if v&0x10 else x
        if mn=='SEP': m=1 if v&0x20 else m; x=1 if v&0x10 else x
        out.append('%06X %06X  %-12s %s %s'%(off,pc,' '.join('%02x'%b for b in d[off:off+s]),mn,arg))
        off+=s
    return '\n'.join(out)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read()
    m=int(sys.argv[4]) if len(sys.argv)>4 else 1; x=int(sys.argv[5]) if len(sys.argv)>5 else 1
    print(dis(d,int(sys.argv[2],16),int(sys.argv[3],16),m,x))
