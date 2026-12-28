#!/usr/bin/env python3
"""make_scenes.py "<folder of the PC game>" <output folder>
Makes scenes.bin from YOUR copy of the PC version: the lamps its artists placed for people in 42 live (not filmed) scenes.
The plugin puts them into the Vita's own scenes while they load. The PC game's files are only read. Needs Python 3.9 or newer and numpy.
What this script writes is made from the game: keep it to yourself."""
import sys,os,re,glob,struct,zlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
SIZE={2:4,3:1,4:4,5:4,6:4,10:4,12:4,14:4,19:64,20:16,21:16,24:4,34:16,57:64,128:4}      # bytes a value of each type has
dti=lambda n:~zlib.crc32(n.encode())&0x7fffffff
LAMPS={dti('uInfiniteLight'),dti('uSpotLight'),dti('uPointLight')}; CTRL=0xd001500; PEOPLE=6; SOFT=0.3
USE='イベントのライトを使う'                    # the controller's switch "use the event's lights"
class Track: pass
def tracks(d):
    if d[:6]!=b'SDL\0\x16\0': raise ValueError('another kind of scene script')
    n,=struct.unpack_from('<H',d,6); so,=struct.unpack_from('<I',d,20); r=[]
    for i in range(n):
        t=Track(); t.kind,t.type,c,t.par,nm,t.a,t.b,t.c,ko,vo=struct.unpack_from('<BBHIIIIIII',d,24+32*i); t.i=i; t.count=c; t.name=d[so+nm:d.index(b'\0',so+nm)]; z=SIZE[t.type] if c else 0
        t.keys=list(struct.unpack_from('<%dI'%c,d,ko)) if c else []; t.vals=[d[vo+z*k:vo+z*k+z] for k in range(c)]; t.up=r[t.par] if t.kind>2 and t.kind!=4 else None; r.append(t)
    return r
def lamps(d):
    P=tracks(d); own=lambda u:[t for t in P if t.up is u]; one=lambda u,n:next((t for t in own(u) if t.name==n),None); ints=lambda t:[struct.unpack('<I',v)[0] for v in t.vals] if t else []
    c=[u for u in P if u.kind==2 and u.a==CTRL]
    if len(c)!=1: return None
    c=c[0]; stop=next((t.i for t in P if t.kind==4 and t.i>c.i),len(P)); use=one(c,USE.encode('shift_jis')) or one(c,USE.encode('utf8')); out=[]
    def add(t,up,name=None,keys=None,vals=None): out.append((t.kind,t.type,t.count,up,name or t.name,t.a,t.b,t.c,t.keys if keys is None else keys,t.vals if vals is None else vals))
    def used(f):
        v=b'\0'
        for k,x in zip(use.keys,use.vals) if use else():
            if k&0xffffff>f: break
            v=x
        return v[0]
    if use: add(use,0xffff,USE.encode('utf8'))
    for u in P:
        if u.kind!=2 or not c.i<u.i<stop or u.a not in LAMPS or not any(g&PEOPLE for g in ints(one(u,b'mGroup'))): continue
        col=one(u,b'mColor')
        if not col or not col.vals or not ints(one(u,b'mAttr')) or max(max(struct.unpack('<3f',x[:12])) for x in col.vals)<0.02: continue
        at=len(out); add(u,u.par)
        for t in own(u):
            if t.kind==13: continue                                     # pictures of the PC version
            if t.name==b'ShadowGroup1':                                 # carries our mark: 1/256 = a lamp of ours, 2/256 = the stage's own lamps leave people alone meanwhile
                fr=sorted({k&0xffffff for k in t.keys}|({k&0xffffff for k in use.keys} if use else set())); add(t,at,keys=fr,vals=[struct.pack('<f',(2 if used(f) else 1)/256) for f in fr])
            elif t.name==b'mGroup': add(t,at,vals=[struct.pack('<I',g&PEOPLE) for g in ints(t)])
            elif t.name==b'mColor':                                     # the PC brings bright lamps down with a film curve at the end, the Vita version has none
                v=[]
                for x in t.vals: q=struct.unpack('<3f',x[:12]); m=max(q); k=1/(1+SOFT*m) if m>0 else 1; v.append(struct.pack('<3f',*[a*k for a in q])+x[12:])
                add(t,at,vals=v)
            else: add(t,at)
    if not any(o[0]==2 for o in out): return None
    body=bytearray(); names=bytearray(); where={}; recs=b''
    def put(b,al):
        body.extend(b'\0'*(-len(body)%al)); o=len(body); body.extend(b); return o
    for kind,typ,n,up,name,a,b,c_,keys,vals in out:
        if name not in where: where[name]=len(names); names.extend(name+b'\0')
        ko=put(struct.pack('<%dI'%len(keys),*keys),4) if keys else 0; vo=put(b''.join(vals),16) if vals else 0
        recs+=struct.pack('<BBHIIIIIII',kind,typ,len(keys) if keys else n,up,where[name],a,b,c_,ko,vo)
    body.extend(b'\0'*(-len(body)%16)); return struct.pack('<4I',len(out),len(body),len(names),0)+recs+bytes(body+names)
def scripts(root,want):
    """name of the scene on the Vita -> its script in the PC copy"""
    from make_textures import find_arc
    arc=find_arc(root); base=os.path.dirname(os.path.dirname(os.path.dirname(arc))); fs=[]
    for top in(arc,*glob.glob(os.path.join(glob.escape(base),'dat','DLC_*','arc','DX9NEXT'))):
        for d,_,n in os.walk(top): fs+=[os.path.join(d,f) for f in n if f.lower().endswith('.arc') and 'oft' in f.lower()]
    got={}
    for p in sorted(fs):
        with open(p,'rb') as f:
            h=f.read(8)
            if h[:4]!=b'ARC\0': continue
            t=f.read(80*struct.unpack_from('<H',h,6)[0])
            for i in range(0,len(t)-79,80):
                n=t[i:i+64].split(b'\0')[0].decode('latin1'); v=re.sub(r'_n\\ac$',r'\\ac',n,flags=re.I)
                if v==n or v not in want or v in got: continue
                _,c,u,o=struct.unpack_from('<4I',t,i+64); f.seek(o); b=f.read(c); got[v]=b if c==u&0x1fffffff else zlib.decompress(b)
    return got
def main():
    if len(sys.argv)!=3: sys.exit(__doc__)
    want=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'scenes.txt')).read().split('\n')[:-1]; got=scripts(sys.argv[1],set(want)); E=[]
    for n in want:
        if n not in got: print('not in your PC copy (this scene stays as it is):',n); continue
        l=lamps(got[n])
        if l: h=5381; [h:=(h*33+c)&0xffffffff for c in n.encode()]; E.append((h,l))
    if not E: sys.exit('No scenes found in this PC copy.')
    off=(16+16*len(E)+15)&~15; idx=b'SCN2'+struct.pack('<3I',len(E),0,0); body=bytearray()
    for h,l in E: body.extend(b'\0'*(-len(body)%16)); idx+=struct.pack('<4I',h,off+len(body),len(l),0); body.extend(l)
    out=os.path.join(sys.argv[2],'data','rer2perf'); os.makedirs(out,exist_ok=True); p=os.path.join(out,'scenes.bin'); open(p+'.new','wb').write(idx.ljust(off,b'\0')+body); os.replace(p+'.new',p); print('scenes.bin: lamps for %d of %d scenes'%(len(E),len(want)))
if __name__=='__main__': main()
