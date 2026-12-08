import struct, zlib, bz2, sys, os
def _table():
    seed=0x00100001; t=[0]*0x500
    for i in range(0x100):
        idx=i
        for j in range(5):
            seed=(seed*125+3)%0x2AAAAB; t1=(seed&0xFFFF)<<16
            seed=(seed*125+3)%0x2AAAAB; t2=seed&0xFFFF
            t[idx]=t1|t2; idx+=0x100
    return t
CT=_table()
def h(s,ht):
    s1=0x7FED7FED; s2=0xEEEEEEEE
    for c in s.upper().encode('latin1'):
        v=CT[(ht<<8)+c]; s1=(v^(s1+s2))&0xFFFFFFFF; s2=(c+s1+s2+(s2<<5)+3)&0xFFFFFFFF
    return s1
def dec(data,key):
    n=len(data)//4; v=list(struct.unpack('<%dI'%n,data[:n*4])); s2=0xEEEEEEEE; out=[]
    for x in v:
        s2=(s2+CT[0x400+(key&0xFF)])&0xFFFFFFFF
        y=(x^(key+s2))&0xFFFFFFFF; out.append(y)
        key=((((~key)<<0x15)+0x11111111)|(key>>0x0B))&0xFFFFFFFF
        s2=(y+s2+(s2<<5)+3)&0xFFFFFFFF
    return struct.pack('<%dI'%n,*out)+data[n*4:]
class MPQ:
    def __init__(s,path,off=0x200):
        s.d=open(path,'rb').read(); s.o=off
        f=struct.unpack_from('<4sIIHHIIII',s.d,off)
        s.ss=512<<f[4]; hp,bp,hn,bn=f[5],f[6],f[7],f[8]
        ht=dec(s.d[off+hp:off+hp+hn*16],h('(hash table)',3))
        s.hash=[struct.unpack_from('<IIHHI',ht,i*16) for i in range(hn)]
        avail=len(s.d)-(off+bp); bn2=min(bn,avail//16)
        bt=dec(s.d[off+bp:off+bp+bn2*16],h('(block table)',3))
        s.blk=[struct.unpack_from('<IIII',bt,i*16) for i in range(bn2)]
    def find(s,name):
        n=len(s.hash); i=h(name,0)%n; a=h(name,1); b=h(name,2)
        for k in range(n):
            e=s.hash[(i+k)%n]
            if e[4]==0xFFFFFFFF: return None
            if e[0]==a and e[1]==b and e[4]<len(s.blk): return e[4]
        return None
    def decomp(s,b):
        if not b: return b
        m=b[0]; b=b[1:]
        if m&0x10: b=bz2.decompress(b); return b
        if m&2: return zlib.decompress(b)
        if m==0x08: raise Exception('pklib')
        raise Exception('comp %x'%m)
    def read(s,name):
        bi=s.find(name)
        if bi is None: return None
        pos,csize,fsize,fl=s.blk[bi]; p=s.o+pos
        key=None
        if fl&0x10000:
            base=name.replace('/',chr(92)).split(chr(92))[-1]; key=h(base,3)
            if fl&0x20000: key=((key+pos)^fsize)&0xFFFFFFFF
        if fl&0x1000000:
            raw=s.d[p:p+csize]
            if key is not None: raw=dec(raw,key)
            return s.decomp(raw) if (fl&0x200 and csize<fsize) else raw[:fsize]
        ns=(fsize+s.ss-1)//s.ss
        if not (fl&0x300):
            raw=s.d[p:p+fsize]; return raw
        so=s.d[p:p+(ns+1)*4]
        if key is not None: so=dec(so,(key-1)&0xFFFFFFFF)
        offs=struct.unpack('<%dI'%(ns+1),so); out=b''
        for i in range(ns):
            c=s.d[p+offs[i]:p+offs[i+1]]
            if key is not None: c=dec(c,(key+i)&0xFFFFFFFF)
            exp=min(s.ss,fsize-i*s.ss)
            out+= s.decomp(c) if len(c)<exp else c
        return out
if __name__=='__main__':
    m=MPQ(sys.argv[1]); print('blocks',len(m.blk),'hash',len(m.hash))
    os.makedirs('out',exist_ok=True)
    names=["war3map.j","scripts"+chr(92)+"war3map.j","war3map.w3u","war3map.w3a","war3map.w3t","war3map.w3q","war3map.w3h","war3map.w3i","war3map.wts","war3mapMisc.txt","war3mapSkin.txt","(listfile)","war3map.w3b","war3map.w3d","war3map.lua","war3mapUnits.doo","war3map.w3e"]
    for n in names:
        try:
            d=m.read(n); print(n, None if d is None else len(d))
            if d: open('out/'+n.replace(chr(92),'_'),'wb').write(d)
        except Exception as e: print(n,'ERR',e)
