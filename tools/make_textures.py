#!/usr/bin/env python3
"""Makes patch 2 (better textures) from YOUR copy of the PC version of Resident Evil Revelations 2.

    python3 make_textures.py "<folder of the PC game>" <output folder> [stage ...]

The PC game's files are only read; none of its programs is started. The recipe (textures.rcp.gz) says which picture to take from
which archive and what to do with it. It contains no pictures. Needs Python 3.9 or newer and numpy.
What this script writes is made from the game: keep it to yourself."""
import sys,os,struct,zlib,gzip,time
os.environ.setdefault('OMP_NUM_THREADS','1'); os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import numpy as np
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import texops as T, texrelief as TR
TEX=0x241f5deb; BLOCK={0x85:8,0x87:16}; ARC=None; _dir={}
def find_arc(root):
    for d in(root,*(os.path.join(root,x) for x in sorted(os.listdir(root)) if os.path.isdir(os.path.join(root,x)))):
        a=os.path.join(d,'nativePCNext','arc','DX9NEXT')
        if os.path.isdir(a): return a
    sys.exit('No game files here: '+root+'\n(looked for nativePCNext/arc/DX9NEXT)')
def pc_file(arc,name):
    """one texture file out of a PC archive"""
    p=os.path.join(ARC,arc+'.arc')
    if arc not in _dir:
        if not os.path.isfile(p): raise RuntimeError('missing in your PC copy: '+arc+'.arc')
        with open(p,'rb') as f:
            h=f.read(8); assert h[:4]==b'ARC\0',p
            t=f.read(80*struct.unpack_from('<H',h,6)[0]); d={}
        for i in range(0,len(t),80):
            k,c,u,o=struct.unpack_from('<4I',t,i+64)
            if k==TEX: d[t[i:i+64].split(b'\0')[0].decode('latin1').lower()]=(c,u&0x1fffffff,o)
        _dir[arc]=d
    c,u,o=_dir[arc][name.lower()]
    with open(p,'rb') as f: f.seek(o); b=f.read(c)
    b=b if c==u else zlib.decompress(b); assert b[:4]==b'TEX\0' and len(b)==u,name; return b
def head(d): a,b,c=struct.unpack_from('<3I',d,4); return b&63,(b>>6)&8191,(b>>19)&8191,(c>>8)&255
def blocks(d,l,z):
    m,w,h,f=head(d); W,H=max(w>>l,1),max(h>>l,1); bw,bh=(W+3)//4,(H+3)//4
    return np.frombuffer(d,np.uint8,bw*bh*z,struct.unpack_from('<I',d,0x10+4*l)[0]).reshape(-1,z),W,H
def pixels(d,l):
    z=8 if head(d)[3] in(20,25) else 16; b,W,H=blocks(d,l,z); b=np.ascontiguousarray(b)
    if z==8: t=T.bc1(b)
    else: t=T.bc1(np.ascontiguousarray(b[:,8:]),True); t[:,:,3]=T.bc4(np.ascontiguousarray(b[:,:8]))
    return t.reshape((H+3)//4,(W+3)//4,4,4,4).swapaxes(1,2).reshape((H+3)//4*4,(W+3)//4*4,4)[:H,:W].astype(np.uint8)
def order(b,W,H): o=np.empty_like(b); o[T.morton((W+3)//4,(H+3)//4).ravel()]=b; return o.tobytes()
def redder(b,z,k):
    """painted blood that is almost black gets more red; everything else in the blocks stays"""
    a=np.frombuffer(b,np.uint8).reshape(-1,z).copy(); at=z-8; c=np.ascontiguousarray(a[:,at:at+4]).view('<u2').copy(); r=(c>>11).astype(int)
    q=((np.minimum(31,np.floor(r*k+.5).astype(int))<<11)|(c&0x7ff)).astype('<u2')
    bad=((c[:,0]>c[:,1])!=(q[:,0]>q[:,1]))|((c[:,0]==c[:,1])!=(q[:,0]==q[:,1]))
    if z==8: q[bad]=c[bad]
    a[:,at:at+4]=np.ascontiguousarray(q).view(np.uint8); return a.tobytes()
_f={}
def _fac(st):
    if st not in _f: _f.clear(); _f[st]=T.fac_read(os.path.join(os.path.dirname(os.path.abspath(__file__)),'corners',st+'.lmf'))
    return _f[st]
def make(job):
    """op: C = the PC's blocks from size level `l` on | H = the same, largest size made again from the next larger one | N<l0> = net, all sizes made again from level l0 | M<l0> = the same for pictures with 8 bits of alpha, level l0 itself stays
    T = trees: soft edge, made from the largest PC picture | B = bump map | L<stage>:<entry> = light map: bright places softened, then times the factors of our own light calculation (corners/<stage>.lmf) | +R<factor> = more red | +P<archive>|<bump map> or +P= : painted relief from the PC's bump map, or from the picture itself (texrelief.py) | +G<r,g,b,r,g,b> = colour x factor + offset"""
    i,arc,name,fmt,w,h,mips,size,l,op=job; z=BLOCK[fmt>>24]; op,_,bump=op.partition('+P'); op,_,gain=op.partition('+G'); op,_,red=op.partition('+R'); gain=np.array([float(v) for v in gain.split(',')],np.float32) if gain else None; d=pc_file(arc,name); out=[]
    if gain is not None:                                       # another brightness than the PC's, as on the Vita: all sizes made again
        for j in range(mips):
            q=pixels(d,l+j)[...,:3].astype(np.float32)
            if j==0 and op[0]=='H': q=q+(T.small(pixels(d,l-1)[...,:3])-q)*float(op[1:] or 1)
            out.append(order(T.bc1enc(np.clip(q*gain[:3]+gain[3:],0,255)),q.shape[1],q.shape[0]))
    elif op[0] in'CH':
        for j in range(mips): b,W,H=blocks(d,l+j,z); out.append(order(b,W,H))
        if op[0]=='H':
            pc=pixels(d,l)[...,:3].astype(np.float32); big=T.small(pixels(d,l-1)[...,:3]); f=float(op[1:] or 1); out[0]=order(T.bc1enc(pc+(big-pc)*f if f<1 else big),w,h)
    elif op[0]=='N':
        l0=int(op[1:]); m,pw,ph,_=head(d)
        for j,x in enumerate(T.fix(pixels(d,l0),l-l0+mips)):
            if l0+j>=l: out.append(order(x[0],max(pw>>(l0+j),1),max(ph>>(l0+j),1)))
    elif op[0]=='M':
        l0=int(op[1:]); m,pw,ph,_=head(d)
        for j,x in enumerate(T.fix(pixels(d,l0),l-l0+mips)):
            if l0+j<l: continue
            W,H=max(pw>>(l0+j),1),max(ph>>(l0+j),1)
            if not j: b,_,_=blocks(d,l0,16)
            else:
                on=np.pad(x[2],((0,-H%4),(0,-W%4)),'edge'); on=on.reshape(on.shape[0]//4,4,on.shape[1]//4,4).swapaxes(1,2).reshape(-1,16)
                q=(np.where(on,0,1).astype(np.uint64)<<(np.uint64(3)*np.arange(16,dtype=np.uint64))).sum(1,dtype=np.uint64); al=np.zeros((len(on),8),np.uint8); al[:,0]=255; al[:,2:]=q.view(np.uint8).reshape(-1,8)[:,:6]
                b=np.concatenate([al,np.ascontiguousarray(x[0]).view(np.uint8).reshape(-1,8)],1)
            out.append(order(b,W,H))
    elif op[0]=='L':
        st,_,h8=op[1:].partition(':'); fac,mv=_fac(st)[h8] if st else (None,None); z0=16 if head(d)[3]!=20 else 8; px=None; light=None
        for j in range(mips):
            if mv is not None:                                          # the PC arranges this one differently
                light=np.minimum(T.moved(T.lightof(pixels(d,l).astype(np.float32)/255),mv).astype(np.float32),1e9 if z==16 else 1) if j==0 else light.reshape(light.shape[0]//2,2,light.shape[1]//2,2,3).mean((1,3)); H,W=light.shape[:2]; b=None
            elif z==16: b,W,H=blocks(d,l+j,16); b=T.soft(b,1.,.8)[0]; light=T.lightof(T.unpack(b,16,W,H)) if fac is not None else None
            else:                                                       # the Vita's kind without alpha: light at most 1
                if px is None: px=pixels(d,l).astype(np.float32); px=np.clip(px[...,:3]/np.maximum(px[...,3:],1)*255 if z0==16 else px[...,:3],0,255)
                else: px=px.reshape(px.shape[0]//2,2,px.shape[1]//2,2,3).mean((1,3))
                H,W=px.shape[:2]; b=T.nenc(px); light=px/255
            if fac is not None: b=T.relight(b,z,light,fac)
            out.append(order(b,W,H))
    elif op[0]=='T':
        for q,al in T.softleaf(pixels(d,0),l,mips): out.append(order(T.bc3enc(q,al),al.shape[1],al.shape[0]))
    elif op[0]=='B':
        t=T.vec(pixels(d,l)); t/=np.maximum(np.linalg.norm(t,axis=-1,keepdims=True),1e-6)
        while min(t.shape[:2])>=4 and len(out)<mips: out.append(order(T.nenc(T.rgb(t)),t.shape[1],t.shape[0])); t=T.nhalf(t)
    else: raise RuntimeError('unknown step '+op)
    b=b''.join(out)[:size]; assert len(b)==size,(name,op,len(b),size)
    if red: b=redder(b,z,float(red))
    if bump:
        if bump=='=': a=pixels(d,0)/255.; D=TR.from_colour(a)
        else: D=TR.from_bump(pixels(pc_file(*bump.split('|',1)),0)/255.)
        b=TR.paint(b,z,w,h,mips,D)
    return i,b
def start(a): global ARC; ARC=a
def main():
    global ARC
    if len(sys.argv)<3: sys.exit(__doc__)
    ARC=find_arc(sys.argv[1]); out=os.path.join(sys.argv[2],'data','rer2perf','tex'); os.makedirs(out,exist_ok=True); want=set(sys.argv[3:]); t0=time.time()
    pics=[]; files={}                                         # recipe: P = a picture, F = a file of the pack, E = an entry of that file
    with gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'textures.rcp.gz'),'rt') as f:
        for x in(l.rstrip('\n').split('\t') for l in f):
            if x[0]=='P': pics.append((len(pics),x[1],x[2],int(x[3],16),*map(int,x[4:9]),x[9]))
            elif x[0]=='F': cur=files.setdefault(x[1],[])
            elif x[0]=='E': cur.append((int(x[1],16),int(x[2]),int(x[3]),int(x[4])))
    names=[n for n in files if not want or n in want]
    if want-set(files): sys.exit('not in the recipe: '+' '.join(sorted(want-set(files))))
    names.sort(key=lambda s:(s=='chara',s[1]=='1',s)); owner={}
    for n in names:
        if n!='chara':
            for e in files[n]: owner.setdefault(e[1],n)
    where={}; meta={}; total=0; cpus=max(1,min(4,(os.cpu_count() or 2)//2))
    with ProcessPoolExecutor(cpus,initializer=start,initargs=(ARC,)) as ex:
        for k,n in enumerate(names):
            L=files[n]; own=sorted({e[1] for e in L if n=='chara' or owner[e[1]]==n}); data=dict(ex.map(make,[pics[i] for i in own],chunksize=8)); D=bytearray(); tab=[]
            O=[] if n=='chara' else sorted({owner[e[1]] for e in L}-{n}); assert len(O)<=15
            do=(16+32*len(L)+4095)&~4095 if n=='chara' else (32+16*len(O)+32*len(L)+4095)&~4095
            for hsh,i,ow,oh in L:
                _,_,_,fmt,w,h,mips,size,_,_=pics[i]
                if i in data:
                    if (n,i) not in where: D+=bytes(-len(D)&255); where[n,i]=len(D); D+=data[i]
                    at,who=where[n,i],0
                else: o=owner[i]; at,who=meta[o][2]+where[o,i],1+O.index(o)
                tab.append(struct.pack('<2I4H4I',hsh,fmt,w,h,ow,oh,mips,at,size,who))
            t=b''.join(tab)
            if n=='chara': b=(struct.pack('<4s3I',b'TXP1',len(L),do,len(D))+t).ljust(do,b'\0')+D
            else:
                hd=b''.join(struct.pack('<4I',int(o[1:]),meta[o][0],meta[o][1],0) for o in O); st=zlib.crc32(bytes(D),zlib.crc32(hd+t)) or 1
                b=(struct.pack('<4s7I',b'TXP2',len(L),do,len(D),st,len(O),0,0)+hd+t).ljust(do,b'\0')+D; meta[n]=(st,len(b),do)
            p=os.path.join(out,n+'.bin')
            with open(p+'.part','wb') as f: f.write(b)
            os.replace(p+'.part',p); total+=len(b); print('%3d of %d  %-6s %4d textures  %6.1f MB  (%d s)'%(k+1,len(names),n,len(L),len(b)/1e6,time.time()-t0),flush=True)
    with open(os.path.join(sys.argv[2],'data','rer2perf','tex.txt'),'w') as f: f.write('1\n')
    print('Done: %.0f MB. Copy the contents of %s to ux0: on the Vita.'%(total/1e6,sys.argv[2]))
if __name__=='__main__': main()
