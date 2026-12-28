#!/usr/bin/env python3
"""Makes the three patches from YOUR copies of the game. Nothing is uploaded, and your copies are only read.

    python3 make_all.py <decrypted eboot.bin of the Vita game, update 1.04> "<folder of the PC game>" <output folder>

Only some of the patches: add 1, 2 or 3 at the end, for example "1 3". Patch 1 alone does not need the PC game: write - instead of its folder.
Needs Python 3.9 or newer; numpy for patch 2; ffmpeg and a C compiler for patch 3. Takes about 10 to 20 minutes and 1.5 GB of space.
What comes out contains parts of your game: keep it to yourself."""
import sys,os,shutil,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); OURS=os.path.dirname(HERE); PART={'1':'1-optimizations','2':'2-textures','3':'3-sound'}
def tool(name,*a):
    print('\n== '+name,flush=True)
    if subprocess.call([sys.executable,os.path.join(HERE,name),*a]): sys.exit('\nStopped: '+name+' did not finish. The message above says why. Nothing on the Vita was changed.')
def encoder():
    exe=os.path.join(HERE,'at9enc'+('.exe' if os.name=='nt' else ''))
    if os.path.isfile(exe): return
    cc=next((c for c in('cc','gcc','clang') if shutil.which(c)),None)
    if not cc: sys.exit('Patch 3 needs a C compiler (gcc or clang) to build the sound encoder, or a finished at9enc next to this script.')
    d=os.path.join(HERE,'encoder'); src=[os.path.join(d,'at9enc.c')]+[os.path.join(d,'ext','LibAtrac9','C','src',f) for f in sorted(os.listdir(os.path.join(d,'ext','LibAtrac9','C','src'))) if f.endswith('.c')]
    print('Building the sound encoder ...',flush=True)
    if subprocess.call([cc,'-O2','-ffp-contract=off','-o',exe,*src,'-lm']): sys.exit('The sound encoder could not be built.')
def main():
    if len(sys.argv)<4: sys.exit(__doc__)
    eboot,pc,out=sys.argv[1:4]; want=[a for a in sys.argv[4:]] or ['1','2','3']
    if set(want)-set(PART): sys.exit('Patches are 1, 2 and 3.')
    # everything that can be missing is looked for before the long work begins
    if '1' in want and not os.path.isfile(eboot): sys.exit('Not found: '+eboot)
    if set(want)&{'2','3'} and not os.path.isdir(pc): sys.exit('Patches 2 and 3 need the PC game. Not found: '+pc)
    if '2' in want:
        try: import numpy
        except ImportError: sys.exit('Patch 2 needs numpy: python3 -m pip install numpy')
    if '3' in want:
        if not shutil.which('ffmpeg'): sys.exit('Patch 3 needs ffmpeg.')
        encoder()
    os.makedirs(out,exist_ok=True)
    if shutil.disk_usage(out).free<1.5e9: sys.exit('Less than 1.5 GB free in '+out)
    for k in want: shutil.copytree(os.path.join(OURS,PART[k]),os.path.join(out,PART[k]),dirs_exist_ok=True)
    d={k:os.path.join(out,v) for k,v in PART.items()}
    if '1' in want: tool('make_program.py',eboot,d['1'])
    if '2' in want: tool('make_textures.py',pc,d['2']); tool('make_light.py',pc,d['2']); tool('make_scenes.py',pc,d['2'])
    if '3' in want: tool('make_sound.py',pc,d['3'])
    bad=[]
    for l in open(os.path.join(HERE,'files.txt'),encoding='utf-8'):
        part,name=l.rstrip('\n').split('/',1)
        if part[0] in want and not (os.path.isfile(os.path.join(out,part,name)) and os.path.getsize(os.path.join(out,part,name))): bad.append(part+'/'+name)
    if bad: sys.exit('\nNOT COMPLETE, missing: '+', '.join(bad[:12]))
    print('\nAll files are there. Copy the CONTENTS of',', '.join(PART[k] for k in want),'to ux0: on the Vita, as the README describes.')
if __name__=='__main__': main()
