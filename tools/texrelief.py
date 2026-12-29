"""Painted relief: the Vita version has no bump maps for many walls and grounds. The shape stored in the PC's bump map (or, where the PC has none, the picture's own light and dark)
is painted into the colour picture: cracks a little darker, edges a little lighter. Sizes and formats stay the same. Needs numpy only."""
import numpy as np
import texops as T
K=.35                                                            # strength
def blur(a,s):
    k=np.exp(-np.arange(-3*s,3*s+1)**2/2/s/s); k/=k.sum(); r=len(k)//2
    for ax in(0,1): a=sum(k[i]*np.roll(a,i-r,ax) for i in range(len(k)))
    return a
def unit(c): return c/(c.std()+1e-6)
def from_bump(nm):                                               # picture 0..1, h,w,4 -> relief -1..1 (curvature at three sizes)
    x,y=(nm[...,3],nm[...,1]) if nm[...,3].std()>.004 else (nm[...,0],nm[...,1]); x=2*x-1; y=2*y-1; x=x-x.mean(); y=y-y.mean()
    z=np.sqrt(np.clip(1-x*x-y*y,.05,1)); sx,sy=x/z,y/z; q=np.roll(sx,-1,1)-np.roll(sx,1,1)+np.roll(sy,-1,0)-np.roll(sy,1,0)
    D=sum(w*unit(blur(q,s)) for s,w in((1,.45),(3,.35),(8,.2))); return np.tanh(D*.8)*min(1,np.hypot(sx,sy).mean()/.12)
def from_colour(c):
    h=np.log(c[...,:3]@np.array([.3,.59,.11])+.03); D=0
    for z,w in((1,.35),(3,.35),(8,.3)): d=blur(h,z)-blur(h,3*z); D=D+w*unit(d)
    D=np.tanh(D*.8)*.7; return np.where(D>0,D*.45,D)
def fit(m,h,w):
    H,W=m.shape
    while H>=2*h and W>=2*w: m=m.reshape(H//2,2,W//2,2).mean((1,3)); H//=2; W//=2
    for ax,n in((0,h),(1,w)):                                    # smaller bump map than picture: straight lines between the points
        N=m.shape[ax]
        if N==n: continue
        x=np.clip((np.arange(n)+.5)*N/n-.5,0,N-1); i=np.minimum(x.astype(int),N-2); f=(x-i).reshape((-1,1) if ax==0 else (1,-1)); m=np.take(m,i,ax)*(1-f)+np.take(m,i+1,ax)*f
    return m
def e565(c): c=np.clip(c,0,255); return ((c[...,0]*31/255+.5).astype(np.uint32)<<11)|((c[...,1]*63/255+.5).astype(np.uint32)<<5)|(c[...,2]*31/255+.5).astype(np.uint32)
def d565(v): v=v.astype(np.int64); return np.stack([(v>>11)*255/31,((v>>5)&63)*255/63,(v&31)*255/31],-1)
def enc4(B):                                                     # n,16,3 -> n,8: four colours along the widest direction, one least squares step
    m=B.mean(1,keepdims=True); D=B-m; C=np.einsum('nij,nik->njk',D,D); v=np.ones((len(B),3))
    for _ in range(6): v=np.einsum('njk,nk->nj',C,v)+1e-6; v/=np.linalg.norm(v,axis=1,keepdims=True)
    t=np.einsum('nij,nj->ni',D,v); lo,hi=m[:,0]+v*t.min(1)[:,None],m[:,0]+v*t.max(1)[:,None]; best=None
    for it in range(2):
        a,b=e565(hi),e565(lo); a,b=np.maximum(a,b),np.minimum(a,b); s=a==b; a=np.where(s&(a<65535),a+1,a); b=np.where(s&(a==65535)&(b>0),b-(a==b),b)
        A,Z=d565(a),d565(b); P=np.stack([A,Z,(2*A+Z)/3,(A+2*Z)/3],1); d=((B[:,:,None]-P[:,None])**2).sum(-1); q=d.argmin(-1); e=d.min(-1).sum(1)
        if best is None: best=[a,b,q,e]
        else: k=e<best[3]; best=[np.where(k if x.ndim==1 else k[:,None],x,y) for x,y in zip((a,b,q,e),best)]
        w=np.array([1,0,2/3,1/3])[q]; u=1-w; aa,bb,ab=(w*w).sum(1),(u*u).sum(1),(w*u).sum(1); det=aa*bb-ab*ab; ok=det>1e-3; det=np.where(ok,det,1); X,Y=np.einsum('ni,nij->nj',w,B),np.einsum('ni,nij->nj',u,B)
        hi=np.where(ok[:,None],(X*bb[:,None]-Y*ab[:,None])/det[:,None],hi); lo=np.where(ok[:,None],(Y*aa[:,None]-X*ab[:,None])/det[:,None],lo)
    a,b,q,_=best; o=np.zeros((len(B),2),np.uint32); o[:,0]=a.astype(np.uint32)|(b.astype(np.uint32)<<16); o[:,1]=(q.astype(np.uint32)<<(2*np.arange(16,dtype=np.uint32))).sum(1,dtype=np.uint32); return o.view(np.uint8).reshape(-1,8)
def paint(b,z,w,h,mips,D):
    """b = finished picture (all sizes, blocks in the Vita's order), D = relief -1..1 -> the same with the relief in it"""
    M=np.clip(1+K*np.asarray(D,'f2').astype('f4'),.6,1.35); d=bytearray(b); p=0
    for l in range(mips):
        W,H=max(w>>l,1),max(h>>l,1)
        if min(W,H)<4: break
        bw,bh=W//4,H//4; n=bw*bh; raw=np.frombuffer(bytes(d[p:p+n*z]),np.uint8).reshape(-1,z).copy(); ix=T.morton(bw,bh).ravel(); o=raw[ix]; c=o[:,z-8:]
        m=fit(M,H,W); m=(m/m.mean()).reshape(bh,4,bw,4).swapaxes(1,2).reshape(-1,16); q=T.bc1(np.ascontiguousarray(c),z==16)
        go=(abs(m-1).max(1)>.015)&(q[...,3].min(1)==255); X=np.clip(q[go][...,:3]*m[go][...,None],0,255)
        if go.any(): c=c.copy(); c[go]=np.concatenate([enc4(X[j:j+20000]) for j in range(0,len(X),20000)]); o[:,z-8:]=c; raw[ix]=o; d[p:p+n*z]=raw.tobytes()
        p+=n*z
    return bytes(d)
