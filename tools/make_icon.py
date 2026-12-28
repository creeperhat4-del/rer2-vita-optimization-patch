#!/usr/bin/env python3
"""Makes the new home screen icon from YOUR copies of the game.

    python3 make_icon.py <pic0.png of the Vita game (sce_sys/pic0.png)> "<folder of the PC game>" <output folder>

Needs Python 3.9 or newer, numpy and Pillow. The eye comes from the Vita game's title picture, the logo from the PC version.
The icon consists of the game's art: keep it to yourself."""
import struct,io,sys,os
if len(sys.argv)!=4: sys.exit(__doc__)
import numpy as np; from PIL import Image,ImageFilter,ImageEnhance
W=512
def dds(n,dxgi):
    p=next((q for q in(os.path.join(a,'nativePCNext','ui','40_tex',n) for a in[sys.argv[2]]+[os.path.join(sys.argv[2],x) for x in sorted(os.listdir(sys.argv[2]))]) if os.path.isfile(q)),None)
    if not p: sys.exit('Not found in the PC game: nativePCNext/ui/40_tex/'+n)
    d=open(p,'rb').read()[20:]
    h=struct.pack('<4s7I44x',b'DDS ',124,0x81007,512,1024,len(d),0,1)+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<5I',dxgi,3,0,1,0)
    return Image.open(io.BytesIO(h+d)).convert('RGBA')
def logo():
    a=np.asarray(dds('title_re_r_ID_HQ.tex',77)).astype(float)/255; Y,cr,cb=a[...,3],a[...,0],a[...,2]
    m=Y>.7; w=(slice(150,350),slice(60,860)); n0=[np.median(c[w][m[w]]) for c in (cr,cb)]
    r,b=cr-n0[0],cb-n0[1]; k=1.6
    rgb=np.stack([Y+1.402*r*k,Y-.714*r*k-.344*b*k,Y+1.772*b*k],-1); al=np.clip(Y*2.2,0,1); rgb=np.where(al[...,None]>0,rgb/np.maximum(al,.05)[...,None],0)
    rgb[:,860:]*=np.array([1.35,.7,.45]); al[:,860:]=np.clip(al[:,860:]*1.5,0,1)          # the red 2 is dark at this size
    return Image.fromarray((np.clip(np.dstack([rgb,al]),0,1)*255).astype(np.uint8)).crop((45,160,980,350))
def main():
    p=Image.open(sys.argv[1]).convert('RGB'); L=logo()
    def sq(cx,cy,r): c=p.filter(ImageFilter.GaussianBlur(1.1)).crop((cx-r,cy-r,cx+r,cy+r)).resize((W,W),Image.LANCZOS); c=ImageEnhance.Brightness(c).enhance(1.35); return ImageEnhance.Contrast(c).enhance(1.05)
    def shade(im,y0,y1,d):
        g=np.asarray(im).astype(float); v=np.ones(W); yy=np.arange(W); v=1-d*np.clip((yy-y0)/(y1-y0),0,1); return Image.fromarray((g*v[:,None,None]).astype(np.uint8))
    def put(im,w,y,part=None):
        l=L if part is None else L.crop(part); l=l.resize((w,l.height*w//l.width),Image.LANCZOS); g=Image.new('L',im.size); g.paste(l.split()[3],((W-w)//2,y)); g=g.filter(ImageFilter.GaussianBlur(7)).point(lambda v:min(255,int(v*1.6)))
        im=Image.composite(Image.new('RGB',im.size),im,g); im.paste(l,((W-w)//2,y),l); return im
    A=put(shade(sq(486,330,270),265,395,.88),392,314)
    s=A.resize((128,128),Image.LANCZOS).filter(ImageFilter.UnsharpMask(.6,60,0)).convert('RGB').quantize(256,method=Image.Quantize.MAXCOVERAGE,kmeans=6,dither=Image.Dither.NONE)
    os.makedirs(sys.argv[3],exist_ok=True); o=os.path.join(sys.argv[3],'icon0.png'); s.save(o,optimize=True); print('Written:',o,os.path.getsize(o),'bytes')
if __name__=='__main__': main()
