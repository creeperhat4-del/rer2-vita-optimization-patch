#!/usr/bin/env python3
"""make_light.py <your PC copy of the game> <folder made by make_textures.py>
Makes the two light files of the better textures: torch.lut (the soft rings of the flashlight, worked out from the lamp picture in your PC copy)
and bake/s0100.bin (two light maps of the first level with a lamp added; needs the finished tex/s0100.bin)."""
import sys,os,struct,gzip
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import texops as T
def light(b,S):                                      # blocks in the Vita's order -> light (colour / alpha)
    B=np.frombuffer(b,np.uint8,S*S).reshape(-1,16)[T.morton(S//4,S//4).ravel()]; t=T.unpack(np.ascontiguousarray(B),16,S,S); return t[...,:3]/np.maximum(t[...,3:],1/255)
def base(d,hsh,S):
    """one light map out of a finished texture file"""
    n,do=struct.unpack_from('<2I',d,4); at=16
    if d[:4]==b'TXP2': at=32+16*struct.unpack_from('<I',d,20)[0]
    for i in range(n):
        h,f,w,hh,_,_,m,_,o,sz,who=struct.unpack_from('<2I6H3I',d,at+32*i)
        if h!=hsh: continue
        assert f>>24==0x87 and w==hh and w>=S and (d[:4]!=b'TXP2' or who==0),'another kind of light map'
        o+=do
        while w>S: o+=w*w; w//=2
        return light(d[o:o+S*S],S)
    sys.exit('light map not found in tex/s0100.bin: run make_textures.py first')
def pack(L):
    S=L.shape[0]; a=np.minimum(1,1/np.maximum(L.max(-1),1e-6)); q=np.dstack([np.clip(L*a[...,None],0,1),a])*255; B=q.reshape(S//4,4,S//4,4,4).swapaxes(1,2).reshape(-1,16,4); m=len(B); o=np.zeros((m,16),np.uint8)
    o[:,8:]=T.bc1enc(B[...,:3].reshape(m,4,4,3).swapaxes(0,1).reshape(4,4*m,3)); o[:,:8]=T.enc4(np.rint(B[...,3])); r=np.empty_like(o); r[T.morton(S//4,S//4).ravel()]=o; return r.tobytes()
def torch(pic):
    """brightness of the flashlight from its middle to its edge: the PC's fade x its lamp picture, averaged in rings"""
    im=pic.mean(2); y,x=np.mgrid[:256,:256]; r=np.hypot(x-127.5,y-127.5)/128; R=np.radians; O,I=R(24.5),R(7.5); o,i=R(20),R(7.5)
    ring=np.array([im[(r>=k/64)&(r<(k+1)/64)].mean() for k in range(64)]); u=(np.arange(256)+.5)/256*1.2; th=np.arccos(np.clip(np.cos(O)+u*(np.cos(I)-np.cos(O)),0,1))
    f=np.clip((np.cos(th)-np.cos(o))/(np.cos(i)-np.cos(o)),0,1)**2.5*np.interp(np.tan(th)/np.tan(o),(np.arange(64)+.5)/64,ring)/im[124:132,124:132].mean(); f[th<=1e-6]=1
    return np.stack([np.clip(u,0,1),f]).astype('<f2').tobytes()
def main():
    if len(sys.argv)!=3: sys.exit(__doc__)
    import make_textures as M
    M.ARC=M.find_arc(sys.argv[1]); out=os.path.join(sys.argv[2],'data','rer2perf'); os.makedirs(os.path.join(out,'bake'),exist_ok=True); made={}
    made['torch.lut']=torch(M.pixels(M.pc_file('uWp0830','data\\chara\\wp\\wp0830\\wp0830_light_bm'),0).astype(float)[...,:3]/255)
    d=open(os.path.join(out,'tex','s0100.bin'),'rb').read(); z=gzip.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'light.rcp.gz')).read(); p=0; r=b''
    while p<len(z):
        n,=struct.unpack_from('<I',z,p); hd=z[p+4:p+260]; hsh,_,wh,lv,size,_,nxt=struct.unpack_from('<7I',hd,4); S=wh&0xffff; add=np.frombuffer(z,np.int8,3*S*S,p+260).reshape(3,S,S).transpose(1,2,0)/64; p+=4+n
        L=np.maximum(base(d,hsh,S)+add,0); b=b''
        for _ in range(lv): b+=pack(L); L=(L[::2,::2]+L[1::2,::2]+L[::2,1::2]+L[1::2,1::2])/4
        assert len(b)==size; r=(r+hd+b).ljust(nxt,b'\0')         # nxt: where the next map begins, 0 = last one
    made['bake/s0100.bin']=r
    for k,b in made.items():
        q=os.path.join(out,k); open(q+'.part','wb').write(b); os.replace(q+'.part',q); print('%-16s %7d bytes'%(k,len(b)))
if __name__=='__main__': main()
