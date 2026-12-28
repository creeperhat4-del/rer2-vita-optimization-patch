#!/usr/bin/env python3
"""Makes the changed game program for patch 1 from YOUR copy of the Vita game (PCSE00608, update 1.04).

    python3 make_program.py <decrypted eboot.bin or eboot.elf of update 1.04> <output folder>

The file program.rdp holds only the differences: which parts of your program to copy, and our own 8.6 KB in between.
The result is your game's program with small changes: keep it to yourself."""
import sys,os,struct,zlib
def main():
    if len(sys.argv)!=3: sys.exit(__doc__)
    d=open(sys.argv[1],'rb').read(); p=zlib.decompress(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'program.rdp'),'rb').read())
    m,c0,n0,c1,n1,k=struct.unpack_from('<4s5I',p); assert m==b'RDP1'
    if d[:4]==b'SCE\0':                                                 # a SELF: the program (ELF) lies inside if it is neither encrypted nor packed
        a=struct.unpack_from('<Q',d,0x10)[0]; e=next((d[x:x+n0] for x in(a,0x1000) if d[x:x+4]==b'\x7fELF' and zlib.crc32(d[x:x+n0])==c0),None)
        if e is None: sys.exit('This eboot.bin is still encrypted, packed, or not from update 1.04 of PCSE00608. A decrypted one is needed (see the README).')
    else: e=d
    if len(e)!=n0 or zlib.crc32(e)!=c0: sys.exit('This is not the program of PCSE00608 with update 1.04 (or it was changed by another patch). Nothing was written.')
    o=24; q=o+8*k; out=bytearray()
    for i in range(k):
        a,n=struct.unpack_from('<2I',p,o+8*i)
        if a==0xffffffff: out+=p[q:q+n]; q+=n
        else: out+=e[a:a+n]
    if len(out)!=n1 or zlib.crc32(out)!=c1: sys.exit('The result has a wrong checksum. Nothing was written.')
    f=os.path.join(sys.argv[2],'rePatch','PCSE00608'); os.makedirs(f,exist_ok=True)
    with open(os.path.join(f,'eboot.bin'),'wb') as h: h.write(out)
    print('Written:',os.path.join(f,'eboot.bin'))
if __name__=='__main__': main()
