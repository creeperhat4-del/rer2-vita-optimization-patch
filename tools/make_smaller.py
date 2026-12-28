#!/usr/bin/env python3
"""Makes the smaller game file (way B, experimental) from YOUR decrypted copy of the Vita game.

    python3 make_smaller.py <folder with package.dat and toc.dat> <folder with toc2.dat of update 1.04> <output folder>

Files that update 1.04 has replaced are left out; the game never reads them. Every file that stays is copied as it is and
read back afterwards. The result is the game's data: keep it to yourself."""
import sys,os,struct,hashlib
def toc(f):
    t=open(f,'rb').read(); a,n,s=struct.unpack_from('<3I',t); assert a==12 and len(t)>=12+24*s; return t,{h:(i,u,c,o) for i in range(s) for h,u,c,z,o in (struct.unpack_from('<4IQ',t,12+24*i),) if h or u or c or o}
def size(u,c): return c if u==c else c+2*((u+4095)//4096)
def main(A,B,C):
    t,E=toc(A+'/toc.dat'); _,P=toc(B+'/toc2.dat'); src=A+'/package.dat'; L=sorted(E.items(),key=lambda x:x[1][3]); al=0
    for h,(i,u,c,o) in L: al|=o
    al=min(al&-al or 4096,4096); keep=[(h,)+v for h,v in L if h not in P]; T=bytearray(t); os.makedirs(C,exist_ok=True); at=L[0][1][3]; sums=[]
    with open(src,'rb') as f,open(C+'/package.dat','wb') as g:
        g.write(f.read(at))
        for h,i,u,c,o in keep:
            pad=-at%al; g.write(bytes(pad)); at+=pad; n=size(u,c); f.seek(o); b=f.read(n); assert len(b)==n; g.write(b); struct.pack_into('<Q',T,12+24*i+16,at); sums.append(hashlib.blake2b(b,digest_size=8).digest()); at+=n
    for h,(i,u,c,o) in E.items():
        if h in P: struct.pack_into('<Q',T,12+24*i+16,0)
    open(C+'/toc.dat','wb').write(T)
    _,N=toc(C+'/toc.dat'); assert len(N)==len(E)                    # read back through the new table
    with open(C+'/package.dat','rb') as g:
        for (h,i,u,c,o),s in zip(keep,sums): j,u2,c2,o2=N[h]; assert (j,u2,c2)==(i,u,c); g.seek(o2); assert hashlib.blake2b(g.read(size(u,c)),digest_size=8).digest()==s
    print(len(E),'files,',len(E)-len(keep),'replaced by the update and left out; alignment',al,'; %.0f -> %.0f MB; every file that stays read back and the same'%(os.path.getsize(src)/1e6,os.path.getsize(C+'/package.dat')/1e6))
if __name__=='__main__':
    if len(sys.argv)!=4: sys.exit(__doc__)
    main(sys.argv[1],sys.argv[2],os.path.join(sys.argv[3],'rePatch','PCSE00608','nativePSVita','arc'))
