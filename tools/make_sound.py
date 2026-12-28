#!/usr/bin/env python3
"""Makes patch 3 (better sound) from YOUR copy of the PC version of Resident Evil Revelations 2.

    python3 make_sound.py "<folder of the PC game>" <output folder> [how many, for a quick test]

Needs Python 3.9 or newer, ffmpeg, and the encoder at9enc (see the README for how to build it) next to this script.
The PC game's files are only read. The recipe (sounds.rcp.gz) holds file names and lengths, no sound.
What this script writes is made from the game: keep it to yourself."""
import sys,os,struct,gzip,subprocess,shutil,time,tempfile
from concurrent.futures import ThreadPoolExecutor
RATE,FRAME=24000,48*128*1000//24000//8
HERE=os.path.dirname(os.path.abspath(__file__)); ENC=os.path.join(HERE,'at9enc'+('.exe' if os.name=='nt' else ''))
KEY=bytes.fromhex('c9dc383b'); MIX=[bytes((((x^k)<<4|(x^k)>>4)&255) for x in range(256)) for k in KEY]
def ogg(d):
    """the PC game stores Ogg files with their bytes mixed up"""
    b=bytearray(len(d))
    for i in range(4): b[i::4]=d[i::4].translate(MIX[i])
    b[:4]=b'OggS'; return bytes(b)
def one(t):
    h,p,N,ls,le=t; raw=os.path.join(TMP,h); at9=raw+'.at9'
    try:
        with open(p,'rb') as f: d=f.read()
        if p.endswith('.sngw'): d=ogg(d)
        r=subprocess.run(['ffmpeg','-v','error','-i','-','-ac','1','-ar',str(RATE),'-f','s16le','-'],input=d,stdout=subprocess.PIPE,stderr=subprocess.PIPE); x=r.stdout[:2*N]
        if not x: return h,None,'ffmpeg: '+r.stderr.decode(errors='replace')[:100]
        with open(raw,'wb') as f: f.write(x+bytes(2*N-len(x)))
        r=subprocess.run([ENC,raw,at9,str(RATE),'1',str(FRAME),str(N)]+([str(ls),str(le)] if ls>=0 else []),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        if r.returncode: return h,None,'encoder: '+r.stderr.decode(errors='replace')[:100]
        with open(at9,'rb') as f: return h,f.read(),None
    except OSError as e: return h,None,str(e)
    finally:
        for f in(raw,at9):
            if os.path.exists(f): os.remove(f)
def main():
    global TMP
    if len(sys.argv)<3: sys.exit(__doc__)
    if not shutil.which('ffmpeg'): sys.exit('ffmpeg is missing. Install it and try again.')
    if not os.path.isfile(ENC): sys.exit('The encoder is missing: '+ENC)
    root=next((d for d in [sys.argv[1]]+[os.path.join(sys.argv[1],x) for x in sorted(os.listdir(sys.argv[1]))] if os.path.isdir(os.path.join(d,'nativePCNext','sound'))),None)
    if not root: sys.exit('No game files here: '+sys.argv[1]+'\n(looked for nativePCNext/sound)')
    with gzip.open(os.path.join(HERE,'sounds.rcp.gz'),'rt') as f: L=[l.rstrip('\n').split('\t') for l in f]
    L=[(h,os.path.join(root,*p.split('/')),int(n),int(a),int(b)) for h,p,n,a,b in L]
    if len(sys.argv)>3: L=L[::max(1,len(L)//int(sys.argv[3]))]
    gone=[t[1] for t in L if not os.path.isfile(t[1])]
    if gone: print(len(gone),'sound files are missing in your PC copy (for example %s). The game keeps its own sound for these.'%gone[0])
    L=[t for t in L if os.path.isfile(t[1])]; o=os.path.join(sys.argv[2],'data','rer2perf'); os.makedirs(o,exist_ok=True); t0=time.time(); T=[]; off=bad=0
    at=(16+16*len(L)+4095)&~4095; tmp=os.path.join(o,'snd.bin.part'); cpus=max(1,min(8,(os.cpu_count() or 2)//2))
    with tempfile.TemporaryDirectory(dir=o) as TMP,open(tmp,'wb') as f,ThreadPoolExecutor(cpus) as ex:
        f.write(bytes(at))
        for i in range(0,len(L),200):
            for (h,b,e),t in zip(ex.map(one,L[i:i+200]),L[i:i+200]):
                if b is None:
                    bad+=1; print('left out',t[1],e)
                    if bad>50: f.close(); os.remove(tmp); sys.exit('Stopped: more than 50 sounds could not be made, so something is wrong with the encoder, ffmpeg or the game files (the messages above say what). No sound patch was written.')
                    continue
                T.append(struct.pack('<4I',int(h,16),off,len(b),t[2])); b+=bytes(-len(b)&15); f.write(b); off+=len(b)
            print('%d of %d  (%d s)'%(min(i+200,len(L)),len(L),time.time()-t0),flush=True)
        f.seek(0); f.write(struct.pack('<4s3I',b'SNP1',len(T),at,off)+b''.join(T))
    os.replace(tmp,os.path.join(o,'snd.bin'))
    with open(os.path.join(o,'sndpk.txt'),'w') as f: f.write('1\n')
    print('Done: %d sounds, %.0f MB, %d left out. Copy the contents of %s to ux0: on the Vita.'%(len(T),off/1e6,bad,sys.argv[2]))
if __name__=='__main__': main()
