"""texops.py: the picture calculations of the texture patch (our own code; it contains no picture). Used by make_textures.py."""
import numpy as np

# --- layout and block formats
def morton(w,h):  # index of block (y,x); gxm swizzle: y bit first
    x=np.arange(w,dtype=np.int64)[None,:].repeat(h,0); y=np.arange(h,dtype=np.int64)[:,None].repeat(w,1)
    n=min(w,h); b=n.bit_length()-1; r=np.zeros((h,w),np.int64)
    for i in range(b): r|=((y>>i)&1)<<(2*i); r|=((x>>i)&1)<<(2*i+1)
    r|=((x if w>h else y)>>b)<<(2*b)
    return r
def bc1(b,four=False):
    c=b[:,:4].copy().view('<u2').astype(np.int32); i=b[:,4:8].copy().view('<u4')[:,0]
    def e(v): return np.stack([(v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31],-1)
    a,d=e(c[:,0]),e(c[:,1]); f=(c[:,0]>c[:,1])|four
    p=np.zeros((len(b),4,4),np.int32); p[:,:,3]=255; p[:,0,:3]=a; p[:,1,:3]=d
    p[:,2,:3]=np.where(f[:,None],(2*a+d)//3,(a+d)//2); p[:,3,:3]=np.where(f[:,None],(a+2*d)//3,0); p[:,3,3]=np.where(f,255,0)
    s=(i[:,None]>>(2*np.arange(16,dtype=np.uint32)))&3
    return p[np.arange(len(b))[:,None],s]
def bc4(b):
    a,d=b[:,0].astype(np.int32),b[:,1].astype(np.int32); q=b.copy(); q[:,:2]=0
    v=q.view('<u8')[:,0]>>np.uint64(16); f=a>d; p=np.zeros((len(b),8),np.int32); p[:,0]=a;p[:,1]=d
    for k in range(1,7): p[:,k+1]=np.where(f,((7-k)*a+k*d)//7,((5-k)*a+k*d)//5 if k<5 else (0 if k==5 else 255))
    s=((v[:,None]>>(np.uint64(3)*np.arange(16,dtype=np.uint64)))&np.uint64(7)).astype(np.int64)
    return p[np.arange(len(b))[:,None],s]

# --- nets, fences, leaves: smaller copies that do not break up
GROW=(1,1,1.05,1.1,1.2,1.3,1.4,1.4,1.4,1.4)          # smaller copies get slightly more wire: it is thinner than a texel there and would break up again
def e565(c): c=np.clip(c,0,255); return ((c[...,0]*31/255+.5).astype(np.uint32)<<11)|((c[...,1]*63/255+.5).astype(np.uint32)<<5)|(c[...,2]*31/255+.5).astype(np.uint32)
def d565(v): v=v.astype(np.int64); return np.stack([(v>>11)*255//31,((v>>5)&63)*255//63,(v&31)*255//31],-1).astype(np.float32)
def enc(rgb,on):                                     # rgb float h,w,3; on bool h,w -> blocks n,8
    h,w=on.shape; H,W=(h+3)//4*4,(w+3)//4*4; rgb=np.pad(rgb,((0,H-h),(0,W-w),(0,0)),'edge'); on=np.pad(on,((0,H-h),(0,W-w)),'edge')
    B=rgb.reshape(H//4,4,W//4,4,3).swapaxes(1,2).reshape(-1,16,3); O=on.reshape(H//4,4,W//4,4).swapaxes(1,2).reshape(-1,16)
    y=B@np.array([.3,.59,.11],np.float32); lo=np.where(O,y,1e9).argmin(1); hi=np.where(O,y,-1e9).argmax(1); r=np.arange(len(B))
    a,b=e565(B[r,lo]),e565(B[r,hi]); a,b=np.minimum(a,b),np.maximum(a,b)       # first <= second: three colours + hole
    pa,pb=d565(a),d565(b); P=np.stack([pa,pb,(pa+pb)/2],1); q=((B[:,:,None]-P[:,None])**2).sum(-1).argmin(-1); q=np.where(O,q,3).astype(np.uint32)
    o=np.zeros((len(B),2),np.uint32); o[:,0]=a|(b<<16); o[:,1]=(q<<(2*np.arange(16,dtype=np.uint32))).sum(1,dtype=np.uint32)
    return o.view(np.uint8).reshape(-1,8)
def fix(top,n):
    on0=(top[...,3]>127); share=float(on0.mean()); a=on0.astype(np.float32); c=top[...,:3].astype(np.float32)*a[...,None]; out=[]
    for l in range(n):
        if l:
            h,w=a.shape; fy,fx=2 if h>1 else 1,2 if w>1 else 1
            a=a[:h//fy*fy,:w//fx*fx].reshape(h//fy,fy,w//fx,fx).mean((1,3)); c=c[:h//fy*fy,:w//fx*fx].reshape(h//fy,fy,w//fx,fx,3).mean((1,3))
        want=min(share*GROW[min(l,9)],.98); k=max(1,int(round(want*a.size))); t=np.sort(a.ravel())[::-1][k-1]; on=(a>=max(t-1e-4,1e-3)) if l else on0
        if l and on.mean()>max(2.2*want,want+.25) and (a>t+1e-4).any(): on=a>t+1e-4       # far too many equal ones: leave the group out
        if l and share<.4 and min(a.shape)>4:                # thin wires stay connected: a texel with more wire than its neighbours on both sides (across a line) belongs to the line
            def ridge(ax): p,q=np.roll(a,1,ax),np.roll(a,-1,ax); return (a>=p-1e-4)&(a>=q-1e-4)&((a>p*1.25+.02)|(a>q*1.25+.02))
            line=(ridge(0)|ridge(1))&(a>=.6*share)
            if (on|line).mean()<=.64: on=on|line
        mean=c.sum((0,1))/max(a.sum(),1e-6); rgb=np.where(a[...,None]>1e-3,c/np.maximum(a[...,None],1e-3),mean); out.append((enc(rgb.astype(np.float32),on),float(on.mean()),on))
    return out

# --- trees and branches: half size with a soft edge instead of holes or not (the edge runs between the texels)
def lhalf(x): return x.reshape(x.shape[0]//2,2,x.shape[1]//2,2,*x.shape[2:]).mean((1,3))
def softleaf(top,drop,n):
    a=(top[...,3]>127).astype(np.float32); share=float(a.mean()); c=top[...,:3].astype(np.float32)*a[...,None]; out=[]
    for l in range(drop+n):
        if l: 
            if min(a.shape)<2: break
            a,c=lhalf(a),lhalf(c)
        if l<drop: continue
        q=np.where(a[...,None]>0,c/np.maximum(a[...,None],1e-6),0); k=a>0                   # colour of the tree, carried outwards so that no dark rim shows
        for _ in range(6):
            if k.all(): break
            s=sum(np.roll(q*k[...,None],d,x) for d in(1,-1) for x in(0,1)); m=sum(np.roll(k.astype(np.float32),d,x) for d in(1,-1) for x in(0,1)); w=(~k)&(m>0); q=np.where(w[...,None],s/np.maximum(m,1)[...,None],q); k=k|w
        q=np.where(k[...,None],q,q[k].mean(0) if k.any() else 60)
        t=float(np.quantile(a,1-share)); al=np.clip(a+(.5-min(max(t,.02),.98)),0,1) if l and 0<share<1 else a
        out.append((q,al*255))
    return out
def bc4enc(A):
    h,w=A.shape; B=np.clip(np.rint(A),0,255).astype(np.int64).reshape(h//4,4,w//4,4).swapaxes(1,2).reshape(-1,16); hi,lo=B.max(1),B.min(1); eq=hi==lo; hi=np.where(eq&(hi<255),hi+1,hi); lo=np.where(eq&(hi==255)&(lo==255),254,lo)
    P=np.stack([hi,lo]+[((7-k)*hi+k*lo)//7 for k in range(1,7)],1); q=np.abs(B[:,:,None]-P[:,None]).argmin(-1).astype(np.uint64); v=(q<<(np.uint64(3)*np.arange(16,dtype=np.uint64))).sum(1,dtype=np.uint64)
    return ((v<<np.uint64(16))|hi.astype(np.uint64)|(lo.astype(np.uint64)<<np.uint64(8))).view(np.uint8).reshape(-1,8)
def bc3enc(rgb,al):
    h,w=al.shape; H,W=max((h+3)//4*4,4),max((w+3)//4*4,4); rgb=np.pad(rgb,((0,H-h),(0,W-w),(0,0)),'edge'); al=np.pad(al,((0,H-h),(0,W-w)),'edge')
    B=rgb.reshape(H//4,4,W//4,4,3).swapaxes(1,2).reshape(-1,16,3); y=B@np.array([.3,.59,.11],np.float32); r=np.arange(len(B)); a,b=e565(B[r,y.argmax(1)]),e565(B[r,y.argmin(1)]); a,b=np.maximum(a,b),np.minimum(a,b)
    pa,pb=d565(a),d565(b); P=np.stack([pa,pb,(2*pa+pb)/3,(pa+2*pb)/3],1); q=((B[:,:,None]-P[:,None])**2).sum(-1).argmin(-1).astype(np.uint32)
    o=np.zeros((len(B),2),np.uint32); o[:,0]=a|(b<<16); o[:,1]=(q<<(2*np.arange(16,dtype=np.uint32))).sum(1,dtype=np.uint32)
    return np.concatenate([bc4enc(al),o.view(np.uint8).reshape(-1,8)],1)

# --- half-size colour pictures that stay sharp
def up1(x,ax):                                                                       # doubles one axis like the chip does (pictures repeat)
    a=.75*x+.25*np.roll(x,1,ax); b=.75*x+.25*np.roll(x,-1,ax); s=list(x.shape); s[ax]*=2; o=np.empty(s,x.dtype); i=[slice(None)]*3; i[ax]=slice(0,None,2); o[tuple(i)]=a; i[ax]=slice(1,None,2); o[tuple(i)]=b; return o
def dn1(y,ax):                                                                       # its transpose
    i=[slice(None)]*3; i[ax]=slice(0,None,2); a=y[tuple(i)]; i[ax]=slice(1,None,2); b=y[tuple(i)]; return .75*(a+b)+.25*(np.roll(a,-1,ax)+np.roll(b,1,ax))
def small(f,n=12):
    f=f.astype(np.float32); h,w=f.shape[:2]; x=f.reshape(h//2,2,w//2,2,3).mean((1,3))
    lo=np.minimum.reduce([np.roll(np.roll(x,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)]); hi=np.maximum.reduce([np.roll(np.roll(x,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)])
    r=(hi-lo)*.35+2; lo=np.maximum(lo-r,0); hi=np.minimum(hi+r,255)                 # a little beyond the neighbours is allowed, no halos
    for _ in range(n): x=np.clip(x+.25*dn1(dn1(f-up1(up1(x,0),1),0),1)*1.0,lo,hi)
    return x
def pal(a,b): A,B=d565(a),d565(b); return np.stack([A,B,(2*A+B)/3,(A+2*B)/3],1)
def bc1enc(rgb):
    h,w=rgb.shape[:2]; B=rgb.reshape(h//4,4,w//4,4,3).swapaxes(1,2).reshape(-1,16,3).astype(np.float32); m=B.mean(1,keepdims=True); d=B-m
    v=np.ones((len(B),3),np.float32); C=np.einsum('nij,nik->njk',d,d)
    for _ in range(6): v=np.einsum('njk,nk->nj',C,v); v/=np.maximum(np.abs(v).max(1,keepdims=True),1e-6)
    v/=np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-6); t=(d*v[:,None]).sum(-1); lo,hi=t.min(1),t.max(1); s=(hi-lo)/16
    a=e565(m[:,0]+v*(hi-s)[:,None]); b=e565(m[:,0]+v*(lo+s)[:,None]); best=None; wt=np.array([1,0,2/3,1/3],np.float32)
    for k in range(4):
        P=pal(a,b); q2=((B[:,:,None]-P[:,None])**2).sum(-1); q=q2.argmin(-1); e=np.take_along_axis(q2,q[...,None],2)[...,0].sum(1)
        if best is None: best=[e,a,b,q]
        else: g=e<best[0]; best=[np.where(g,e,best[0]),np.where(g,a,best[1]),np.where(g,b,best[2]),np.where(g[:,None],q,best[3])]
        z=wt[best[3]]; y=1-z; aa,bb,ab=(z*z).sum(1),(y*y).sum(1),(z*y).sum(1); D=aa*bb-ab*ab; ok=D>1e-3; D=np.where(ok,D,1)     # least squares for the two end colours
        p=(z[...,None]*B).sum(1); r=(y[...,None]*B).sum(1); a=np.where(ok,e565((p*bb[:,None]-r*ab[:,None])/D[:,None]),best[1]); b=np.where(ok,e565((r*aa[:,None]-p*ab[:,None])/D[:,None]),best[2])
    e,a,b,q=best; a=a.astype(np.uint32); b=b.astype(np.uint32); sw=a<b; q=np.where(sw[:,None],np.array([1,0,3,2])[q],q); a,b=np.where(sw,b,a),np.where(sw,a,b); q=np.where((a==b)[:,None],0,q).astype(np.uint32)
    o=np.zeros((len(B),2),np.uint32); o[:,0]=a|(b<<16); o[:,1]=(q<<(2*np.arange(16,dtype=np.uint32))).sum(1,dtype=np.uint32); return o.view(np.uint8).reshape(-1,8)

# --- bump maps: PC format -> Vita format
def vec(q):   # PC texels -> unit vectors
    x=q[...,3].astype(np.float32)/127.5-1; y=q[...,1].astype(np.float32)/127.5-1; z=np.sqrt(np.clip(1-x*x-y*y,0,1)); return np.stack([x,y,z],-1)
def rgb(v): c=(v+1)*127.5; c[...,2]=255; return c     # the Vita's own maps have blue = full everywhere (460 of 460)
def nhalf(v):
    h,w=v.shape[:2]; fy,fx=2 if h>1 else 1,2 if w>1 else 1; v=v.reshape(h//fy,fy,w//fx,fx,3).mean((1,3)); return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-6)
def nenc(img):  # float h,w,3 (0..255) -> BC1 blocks, four colours: ends on the main axis, then two rounds of least squares
    h,w=img.shape[:2]; B=img.reshape(h//4,4,w//4,4,3).swapaxes(1,2).reshape(-1,16,3).astype(np.float32); m=B.mean(1,keepdims=True); D=B-m
    C=np.einsum('nki,nkj->nij',D,D); _,V=np.linalg.eigh(C); ax=V[:,:,2]; t=np.einsum('nki,ni->nk',D,ax)
    a=m[:,0]+ax*t.max(1)[:,None]; b=m[:,0]+ax*t.min(1)[:,None]; W=np.array([1,0,2/3,1/3],np.float32); best=None
    for it in range(4):
        A,Z=e565(a),e565(b); s=A<Z; A,Z=np.where(s,Z,A),np.where(s,A,Z); pa,pb=d565(A),d565(Z)
        P=pa[:,None]*W[None,:,None]+pb[:,None]*(1-W)[None,:,None]; e=((B[:,:,None]-P[:,None])**2).sum(-1); q=e.argmin(-1); q=np.where((A==Z)[:,None],0,q); er=np.take_along_axis(e,q[...,None],-1).sum((1,2))
        if best is None: best=[A.copy(),Z.copy(),q.copy(),er.copy()]
        else:
            g=er<best[3]
            for i,x in enumerate((A,Z,q,er)): best[i][g]=x[g]
        k=W[q]; aa=(k*k).sum(1); bb=((1-k)**2).sum(1); ab=(k*(1-k)).sum(1); ra=(k[...,None]*B).sum(1); rb=((1-k)[...,None]*B).sum(1); de=aa*bb-ab*ab; ok=de>1e-4; de=np.where(ok,de,1)[:,None]
        a=np.where(ok[:,None],(bb[:,None]*ra-ab[:,None]*rb)/de,pa); b=np.where(ok[:,None],(aa[:,None]*rb-ab[:,None]*ra)/de,pb)
    A,Z,q,_=best; o=np.zeros((len(B),2),np.uint32); o[:,0]=A|(Z<<16); o[:,1]=(q.astype(np.uint32)<<(2*np.arange(16,dtype=np.uint32))).sum(1,dtype=np.uint32); return o.view(np.uint8).reshape(-1,8)

# --- light maps: no burnt white
LW=np.array([.3,.59,.11])
def pal8(a,d):
    p=np.zeros((len(a),8),np.int32); p[:,0]=a; p[:,1]=d; f=a>d
    for k in range(1,7): p[:,k+1]=np.where(f,((7-k)*a+k*d)//7,((5-k)*a+k*d)//5 if k<5 else (0 if k==5 else 255))
    return p
def enc4(v):                                               # n x 16 alpha values -> BC4 blocks, eight steps between the largest and the smallest
    a,d=v.max(1).astype(np.int32),v.min(1).astype(np.int32); e=a==d; d2=np.where(e&(d>0),d-1,d); a2=np.where(e&(d==0),1,a); p=pal8(a2,d2)
    s=np.abs(v[:,:,None].astype(np.int32)-p[:,None,:]).argmin(2).astype(np.uint64); bits=(s<<(np.uint64(3)*np.arange(16,dtype=np.uint64))).sum(1,dtype=np.uint64)
    o=np.zeros((len(v),8),np.uint8); o[:,0]=a2; o[:,1]=d2; o[:,2:]=bits.view(np.uint8).reshape(-1,8)[:,:6]; return o
def soft(b,knee,room):
    rgb=bc1(np.ascontiguousarray(b[:,8:]),True).reshape(-1,16,4)[...,:3].astype('f4'); al=bc4(np.ascontiguousarray(b[:,:8])).reshape(-1,16).astype('f4')
    al=np.maximum(al,1); L=(rgb/al[...,None])@LW; t=np.where(L>knee,knee+room*(1-np.exp(-(L-knee)/room)),L); hot=(L>knee*1.02).any(1); o=b.copy()
    if hot.any(): o[hot,:8]=enc4(np.clip(np.rint(al[hot]*L[hot]/np.maximum(t[hot],1e-6)),0,255).astype(np.int32))
    return o,hot.mean(),L.max(),(L>1.5).mean()
def unpack(b,z,w,h):
    t=bc1(np.ascontiguousarray(b[:,-8:]),z==16).astype(np.float32); t[:,:,3]=bc4(np.ascontiguousarray(b[:,:8])) if z==16 else 255
    return t.reshape(h//4,w//4,4,4,4).swapaxes(1,2).reshape(h,w,4)/255
# --- new light: the PC's light map x our own calculation (light bounced through the room, darker corners)
_C8=np.array([[np.cos((2*x+1)*u*np.pi/16)*(np.sqrt(1/8) if u==0 else .5) for x in range(8)] for u in range(8)],np.float32)
_W8=(1+.12*(np.arange(8)[:,None]+np.arange(8)[None])).astype(np.float32)
_ZZ=sorted(((u,v) for u in range(8) for v in range(8)),key=lambda t:(t[0]+t[1],t[0])); LOW=.02
def fac_read(path):
    """factor file of a stage -> {number of the light map: (factor grid h,w,3 as power of two, moved points or None)}. Made by our own light calculation; without the PC's light map it is no picture."""
    import lzma,struct
    d=lzma.decompress(open(path,'rb').read()); assert d[:4]==b'LMF1',path; n,=struct.unpack_from('<I',d,4); p=8; out={}
    for _ in range(n):
        h8,h,w,step,mh,mw=struct.unpack_from('<I2Hf2H',d,p); p+=16; full=w>>15; w&=32767; G=[]
        for i in range(3):
            H,W=(h,w) if i==0 or full else (h//2,w//2); m=H*W//64; q=np.frombuffer(d,np.int8,H*W,p).astype(np.int32); p+=H*W; k=np.nonzero(q==-128)[0]; q[k]=np.frombuffer(d,'<i2',len(k),p); p+=2*len(k)
            c=np.zeros((H//8,W//8,8,8),np.float32)
            for j,(u,v) in enumerate(_ZZ): c[...,u,v]=q[j*m:j*m+m].reshape(H//8,W//8)
            c*=_W8*step*(1 if i==0 else 1.5); G.append(np.einsum('ux,abuv,vy->abxy',_C8,c,_C8,optimize=True).swapaxes(1,2).reshape(H,W))
        y,r,b=G[0],grid(G[1],h,w),grid(G[2],h,w); g=-(.3*r+.11*b)/.59; mv=None
        if mh:
            z=np.frombuffer(d,np.uint8,4*mh*mw,p).reshape(2,2,mh,mw).astype(np.uint16); p+=4*mh*mw; z=(z[:,0]|(z[:,1]<<8)).astype(np.int16).astype(np.int64); mv=(np.cumsum(np.cumsum(z,1),2).astype(np.int16)/8.).transpose(1,2,0)
        out['%08x'%h8]=(np.exp2(np.stack([y+r,y+g,y+b],-1)),mv)
    assert p==len(d); return out
def grid(g,h,w):                                          # a grid drawn at another size, soft between the points
    H,W=g.shape[:2]
    if (H,W)==(h,w): return g
    if h<=H and w<=W: return g.reshape(h,H//h,w,W//w,-1).mean((1,3)).reshape((h,w)+g.shape[2:])
    e=(None,)*(g.ndim-2); y=np.clip((np.arange(h)+.5)*H/h-.5,0,H-1); x=np.clip((np.arange(w)+.5)*W/w-.5,0,W-1); i=y.astype(int); j=x.astype(int); a=(y-i).astype(np.float32)[(slice(None),None)+e]; b=(x-j).astype(np.float32)[(None,slice(None))+e]; i1=np.minimum(i+1,H-1); j1=np.minimum(j+1,W-1)
    q=g[i]*(1-a)+g[i1]*a; return q[:,j]*(1-b)+q[:,j1]*b
def lightof(t): return t[...,:3]/np.maximum(t[...,3:],1/255)
def moved(L,mv):                                          # the PC arranges some light maps differently: every point fetched from its place there; then the bright spots softened as in soft()
    h,w=L.shape[:2]; x=mv[...,0]-.5; y=mv[...,1]-.5; i=np.floor(y).astype(int); j=np.floor(x).astype(int); a=(y-i)[...,None]; b=(x-j)[...,None]; f=lambda u,v:L[np.clip(u,0,h-1),np.clip(v,0,w-1)]
    q=(f(i,j)*(1-b)+f(i,j+1)*b)*(1-a)+(f(i+1,j)*(1-b)+f(i+1,j+1)*b)*a; Y=np.maximum(q@LW,1e-6); return q*(np.where(Y>1,1+.8*(1-np.exp(-(Y-1)/.8)),Y)/Y)[...,None]
def pack_light(N,z):                                      # light -> blocks
    h,w=N.shape[:2]; a=np.minimum(1,1/np.maximum(N.max(-1),1e-6)); o=bc1enc(np.clip(N*a[...,None],0,1).astype(np.float32)*255)
    if z==8: return o
    return np.concatenate([enc4(np.rint(a*255).reshape(h//4,4,w//4,4).swapaxes(1,2).reshape(-1,16)),o],1)
def relight(b,z,L,F):
    """blocks b hold the light L (h,w,3): new light = (L + LOW) x factor - LOW; blocks that do not change stay as they are"""
    h,w=L.shape[:2]; N=np.maximum((L+LOW)*grid(F,h,w)-LOW,0)
    if z==8: N=np.minimum(N,1)
    n=pack_light(N,z)
    if b is None: return n
    d=np.abs(N-L).max(-1).reshape(h//4,4,w//4,4).max((1,3)).ravel()>=.004; o=b.copy(); o[d]=n[d]; return o
