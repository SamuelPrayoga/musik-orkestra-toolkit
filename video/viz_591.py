# Music-only sections: big treble clef in the centre with an orchestral spectrum visualisation that follows the audio.
# Frames are drawn at 1920x1080 / 30 fps and piped straight into ffmpeg (one encoded file per section).
import numpy as np, subprocess, sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import soundfile as sf
from scipy.signal import stft
D=os.path.dirname(os.path.abspath(__file__)); W,H=1920,1080; FPS=30
sys.path.insert(0,D); import frames as F
CLEF=ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSerif.ttf',520)
def bands_for(audio,t0,t1,nb=56):
    x,sr=sf.read(audio,dtype='float32'); m=x.mean(1) if x.ndim>1 else x
    a,b=int(t0*sr),int(t1*sr); seg=m[a:b]
    hop=sr//FPS; f,t,Z=stft(seg,sr,nperseg=4096,noverlap=4096-hop,boundary=None,padded=False); M=np.abs(Z)
    edges=np.geomspace(55,9000,nb+1); out=np.zeros((M.shape[1],nb))
    for i in range(nb):
        s=(f>=edges[i])&(f<edges[i+1]); out[:,i]=M[s].mean(0) if s.any() else 0
    db=20*np.log10(out+1e-7); db=np.clip((db-np.percentile(db,20))/(np.percentile(db,99.5)-np.percentile(db,20)),0,1)
    sm=np.zeros_like(db)                                   # fast rise, slow fall
    for k in range(len(db)): sm[k]=db[k] if k==0 else np.maximum(db[k],sm[k-1]*0.88)
    return sm
def base(label):
    im=F.graded(0.6,blur=3.0); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    g='\U0001D11E'; bb=d.textbbox((0,0),g,font=CLEF); w=bb[2]-bb[0]; h=bb[3]-bb[1]
    d.text(((W-w)/2-bb[0],(H-h)/2-bb[1]-90),g,font=CLEF,fill=F.GOLD+(255,))
    f=F.font(F.LORAI,44,500); t=label; tw=d.textlength(t,font=f); d.text(((W-tw)/2,H-150),t,font=f,fill=F.LILAC+(255,))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*0.55))); sh=sh.filter(ImageFilter.GaussianBlur(10))
    out=Image.alpha_composite(im.convert('RGBA'),sh); return Image.alpha_composite(out,lay)
def render(label,audio,t0,t1,prev_png,out_mp4):
    n=round(t1*FPS)-round(t0*FPS); B=base(label); prev=Image.open(prev_png).convert('RGBA')
    sp=bands_for(audio,t0,t1+1)
    nb=sp.shape[1]; cx=W/2; y0=H-235; bw=14; gap=6; span=nb*(bw+gap)
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                        '-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',out_mp4],stdin=subprocess.PIPE)
    for k in range(n):
        fr=B.copy(); d=ImageDraw.Draw(fr,'RGBA'); v=sp[min(k,len(sp)-1)]
        for i in range(nb):                              # mirrored bars, low strings in the middle, high winds at the edges
            hgt=8+150*v[i]**1.4
            for side in (-1,1):
                x=cx+side*(i*(bw+gap)+gap/2)+(0 if side>0 else -bw)
                a=int(120+120*v[i]); col=(236,200,124,a) if i<nb*0.6 else (214,198,228,a)
                d.rounded_rectangle([x,y0-hgt,x+bw,y0],radius=5,fill=col)
                d.rounded_rectangle([x,y0+6,x+bw,y0+6+hgt*0.28],radius=4,fill=col[:3]+(int(a*0.35),))
        if k<FPS:                                        # 1 s crossfade from the previous screen
            fr=Image.blend(prev,fr,k/FPS)
        p.stdin.write(fr.convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    label,audio,t0,t1,prev,out=sys.argv[1],sys.argv[2],float(sys.argv[3]),float(sys.argv[4]),sys.argv[5],sys.argv[6]
    render(label,audio,t0,t1,prev,out); base(label).convert('RGB').save(out.replace('.mp4','_still.png')); print('ok',out)
