"""TRICKSTER AC7 R21. Offline, read-only on the input files."""
import hashlib, struct, json, collections, platform, tempfile, subprocess, sys
from pathlib import Path
kit=Path(__file__).resolve().parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def check(ok,msg):
    if not ok: raise ValueError(msg)
def read_symbols(b,root):
    names=collections.defaultdict(set)
    seen=set()
    def image(p):
        if p in seen:return
        seen.add(p)
        check(struct.unpack_from('<II',b,p)==(0xfeedfacf,0x1000007),'Mach-O x86_64')
        count,size=struct.unpack_from('<II',b,p+16)
        p+=32
        end=p+size
        check(end<=len(b),'load commands')
        for _ in range(count):
            cmd,l=struct.unpack_from('<II',b,p)
            check(l>=8 and p+l<=end,'command length')
            if cmd==0x80000035:
                image(struct.unpack_from('<Q',b,p+16)[0])
            if cmd==2:
                off,num,st,sz=struct.unpack_from('<IIII',b,p+8)
                check(off+num*16<=len(b) and st+sz<=len(b),'symbol bounds')
                for i in range(num):
                    k,ty,sec,_,val=struct.unpack_from('<IBBHQ',b,off+16*i)
                    if not val or k>=sz or ty&0xe0 or ty&14 not in (2,14):continue
                    stop=b.find(b'\0',st+k,st+sz)
                    if stop>st+k:names[val].add(b[st+k:stop].decode(errors='replace'))
            p+=l
        check(p==end,'load command size')
    image(root)
    return names,len(seen)
def compare(b,root,ref):
    names,count=read_symbols(b,root)
    base=0xffffff8000100000
    def table(name,offset):
        pos=[addr for addr,ns in names.items() if name in ns]
        check(len(pos)==1,name)
        addr=pos[0]-base+16
        check(addr>=0 and addr+offset+8<=len(b),'table bounds')
        return addr
    def target(p):
        raw=struct.unpack_from('<Q',b,p)[0]
        check(raw and ((raw>>30)&3)==0,'unexpected pointer')
        return base+(raw&0x3fffffff)
    vt=table('__ZTV19IO80211AWDLProtocol',568*8)
    check(struct.unpack_from('<Q',b,vt+568*8)[0]==0,'table boundary')
    ctrl=table('__ZTV17IO80211Controller',0xdd8)
    check('__ZN17IO80211Controller22createVirtualInterfaceEP10ether_addrj' in names[target(ctrl+0xdd8)],'factory mismatch')
    rows=[]
    for i,(expected,compiled,kind) in enumerate(ref):
        addr=target(vt+8*i)
        ns=names.get(addr,set())
        status='match' if expected in ns else 'different_name' if ns else 'unresolved'
        rows.append(dict(slot=hex(i*8),status=status,kind=kind,reference=expected,compiled=compiled,native=sorted(ns)))
    counts=collections.Counter(r['status'] for r in rows)
    return dict(images=count,factory='0xdd8 match',counts=dict(counts),entries=rows)
