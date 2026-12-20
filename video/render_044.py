# Video lirik BE 44 "Hamuna Na Porsea I" (BL 206), versi drum.  Gaya standar channel; semua lapisan diam digambar sekali, frame digabung dengan OpenCV (uint8).
import numpy as np, subprocess, sys, json, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.signal import stft
from collections import OrderedDict
W,H,FPS=1920,1080,30; TM=json.load(open('times.json')); LY={int(k):v for k,v in TM['LY'].items()}; WT={int(k):v for k,v in TM['WT'].items()}; END=TM['end']; PRE=TM['music']
GF='/usr/share/fonts/truetype/google-fonts/'; LORA=GF+'Lora-Variable.ttf'; LORAI=GF+'Lora-Italic-Variable.ttf'
TITLE='Hamuna Na Porsea I'; NUM='BUKU ENDE 44  ·  BUKU LOGU 206'
WHITE=(250,247,240); GOLD=(240,206,132); SOFT=(212,214,220)
def font(p,s,w): f=ImageFont.truetype(p,s); f.set_variation_by_axes([w]); return f
EV=[(-1,('pre',0,0)),(PRE,('title',0,0)),(TM['fin']+2.8,('close',0,0))]+[(t-.4,('inter',0,0)) for t in TM['inter']]+[(l[0]-.4,('v',n,i)) for n in WT for i,l in enumerate(WT[n])]
EV.sort()
def state(t):
    k=max(i for i,e in enumerate(EV) if t>=e[0]); return k,EV[k][0],EV[k][1]
# latar: terang untuk kartu judul, lebih gelap dan sedikit kabur di belakang lirik
src=cv2.imread('wide.png'); BH,BW=src.shape[:2]
def grade(im,dark):
    a=im.astype(np.float32); g=a.mean(2,keepdims=True); a=g+(a-g)*.88; a=a*(1-dark)+np.array([26,18,15],np.float32)*dark
    y=np.linspace(-1,1,BH)[:,None,None]; x=np.linspace(-1,1,BW)[None,:,None]; a*=np.clip(1-.26*(x**2+y**2),.6,1); return np.clip(a,0,255).astype(np.uint8)
BGL=grade(src,.55); BGT=grade(cv2.GaussianBlur(src,(0,0),3),.60)
def bg(t,k):
    z=(BW/W)/(1+.06*t/END); cx=BW/2+(BW-W*z)*.35*np.sin(t/40); M=np.array([[z,0,cx-W*z/2],[0,z,BH/2-H*z/2]],np.float32)      # kamera pelan, sub-piksel
    f=lambda s: cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    return f(BGL) if k<=0 else f(BGT) if k>=1 else cv2.addWeighted(f(BGL),1-k,f(BGT),k,0)
def center(d,y,t,f,c): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
def draw(st,n,idx,w=-1):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay); A=lambda c,a=255: c+(a,)
    if st in('title','pre'):
        y=350 if st=='title' else 300
        center(d,y,NUM,font(LORA,38,600),A(GOLD)); center(d,y+60,TITLE,font(LORA,112,700),A(WHITE))
        if st=='title': center(d,y+232,'Instrumen orkestra',font(LORAI,44,600),A(WHITE))
        else:
            f=font(LORA,44,500); y=560
            for lab,val in(('Nada dasar','Do = Es'),('Birama · Tempo','4/4 · Andante')):
                d.text((W/2-24-d.textlength(lab,font=f),y),lab,font=f,fill=A((228,228,232))); d.text((W/2+24,y),val,font=f,fill=A(WHITE)); y+=70
            d.line([(W/2,565),(W/2,685)],fill=A(GOLD,180),width=2)
    elif st=='v':
        center(d,130,f'Ayat {n}',font(LORA,42,600),A(GOLD)); f=font(LORA,57,500); y=236
        for i,l in enumerate(LY[n]):
            if i!=idx: center(d,y,l,f,A(WHITE,168))
            else:
                x=(W-d.textlength(l,font=f))/2; sp=d.textlength(' ',font=f)
                for j,wd in enumerate(l.split(' ')): d.text((x,y),wd,font=f,fill=A(GOLD) if j==w else A(WHITE) if j<w else A(WHITE,225)); x+=d.textlength(wd,font=f)+sp
            y+=88 if i%2==0 else 116
    elif st=='inter': center(d,470,'Interlude',font(LORAI,84,500),A(WHITE))
    else: center(d,410,TITLE,font(LORA,92,700),A(WHITE)); center(d,545,'Buku Ende 44  ·  Buku Logu 206',font(LORA,38,600),A(GOLD)); center(d,640,'HKBP Pinangsori, Ressort Pinangsori Habinsaran',font(LORA,32,500),A(WHITE)); center(d,690,'Foto: Christian Advs Sltg',font(LORAI,28,500),A(SOFT))
    al=lay.getchannel('A'); sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(al.point(lambda v:int(v*.85)).filter(ImageFilter.GaussianBlur(7)))
    o=Image.new('RGBA',(W,H),(0,0,0,0)); o.alpha_composite(sh,(2,3)); o.alpha_composite(lay); x0,y0,x1,y1=o.getbbox(); a=np.asarray(o.crop((x0,y0,x1,y1)))
    al=a[...,3:].astype(np.float32)/255; return (x0,y0),(a[...,2::-1]*al).round().astype(np.uint8),np.repeat(255-a[...,3:],3,2)
C=OrderedDict()
def layer(*k):
    if k not in C:
        C[k]=draw(*k)
        if len(C)>12: C.popitem(last=False)
    return C[k]
def put(fr,L,a=1.0):
    (x,y),p,ia=L; r=fr[y:y+p.shape[0],x:x+p.shape[1]]
    if a<1: p=cv2.convertScaleAbs(p,alpha=a); ia=cv2.convertScaleAbs(ia,alpha=a,beta=255*(1-a))
    cv2.add(cv2.multiply(r,ia,scale=1/255),p,dst=r)
def word(st,t): return max([j for j,s in enumerate(WT[st[1]][st[2]]) if t>=s-.05] or [0])
def full(st,t): return layer(*st,word(st,t)) if st[0]=='v' else layer(*st)
# meter stereo: kiri ke kiri, kanan ke kanan
x,sr=sf.read('audio.wav',dtype='float32',always_2d=True); NB=34
def bands(c):
    hop=sr//FPS; f,_,Z=stft(c,sr,nperseg=4096,noverlap=4096-hop,boundary=None,padded=False); M=np.abs(Z); e=np.geomspace(50,9000,NB+1)
    return 20*np.log10(np.stack([M[(f>=e[i])&(f<e[i+1])].mean(0) if ((f>=e[i])&(f<e[i+1])).any() else M[np.abs(f-e[i]).argmin()] for i in range(NB)],1)+1e-7)
B=[bands(x[:,0]),bands(x[:,1])]; al=np.concatenate(B); lo,hi=np.percentile(al,25),np.percentile(al,99.5)
for b in B:
    b[:]=np.clip((b-lo)/(hi-lo),0,1)
    for k in range(1,len(b)): b[k]=np.maximum(b[k],b[k-1]*.86)
def meter(fr,k):
    y=H-58; ro=fr[y-50:y+24]; ov=ro.copy()
    for s,b in((-1,B[0]),(1,B[1])):
        v=b[min(k,len(b)-1)]
        for i in range(NB):
            h=4+40*v[i]**1.3; a=W/2+s*(14+i*13)+(0 if s>0 else -8); c=(GOLD if i<22 else SOFT)[::-1]; a=int(a)
            cv2.rectangle(ov,(a,int(50-h)),(a+7,50),c,-1); m=cv2.addWeighted(ro[55:74],.75,np.full_like(ro[55:74],c),.25,0); e=55+int(h*.3); ov[55:e,a:a+8]=m[:e-55,a:a+8]
    cv2.addWeighted(ov,.72,ro,.28,0,dst=ro)
XF=.8
def frame(k):
    t=k/FPS; i,t0,st=state(t); a=min(1,(t-t0)/XF); dark=lambda s: 0 if s[0] in('title','pre') else 1
    prev=EV[i-1][1] if i else st; kd=dark(prev)+(dark(st)-dark(prev))*a if i else 0
    fr=bg(t,kd)
    if a<1 and i:
        same=prev[0]=='v'==st[0] and prev[1]==st[1]                     # dalam satu ayat: baris berganti tanpa berkedip
        L1=full(prev,t0+9) if prev[0]=='v' else layer(*prev); L2=full(st,t)
        if same:
            f2=fr.copy(); put(fr,L1); put(f2,L2); fr=cv2.addWeighted(fr,1-a,f2,a,0)
        else: put(fr,L1,max(0,1-2*a)); put(fr,L2,max(0,2*a-1))
    else: put(fr,full(st,t))
    if t>=PRE: meter(fr,k)
    g=min(1,t/.5,max(0,(END-t)/2.5))
    return fr if g>=1 else cv2.convertScaleAbs(fr,alpha=g)
if __name__=='__main__':
    if sys.argv[1]=='uji':
        for s in sys.argv[2:]: cv2.imwrite(f'uji_{s}.jpg',cv2.resize(frame(int(float(s)*FPS)),(960,540),interpolation=cv2.INTER_AREA))
    else:
        k0,k1,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; cv2.setNumThreads(1)
        p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',out],stdin=subprocess.PIPE)
        for k in range(k0,k1): p.stdin.write(frame(k).tobytes())
        p.stdin.close(); assert p.wait()==0; print('ok',out)
