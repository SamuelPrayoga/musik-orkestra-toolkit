# Channel trailer v2 -- "launch event" look: midnight background with a slow warm spotlight, thin gold frame and rules,
# serif titles revealed with a soft wipe, a large faint outlined Buku Ende number behind, and a fine gold spectrum line.
import json, subprocess, sys, numpy as np, cv2, soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1920,1080,30
TL=json.load(open('timeline.json')); SEG=TL['seg']; TOT=TL['total']
_META={'192':'Do = F  ·  4/4  ·  Andante','51':'Do = F  ·  3/4  ·  Moderato','52':'Do = Es  ·  4/4  ·  Moderato',
      '62':'Do = Es  ·  4/4  ·  Moderato','605':'Do = D  ·  2/4  ·  Allegro moderato','610':'Do = D  ·  4/4  ·  Allegro moderato'}
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'; LORAI='/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def font(p,s,w):
    f=ImageFont.truetype(p,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
GOLD=(217,180,106); IVORY=(246,240,228); SOFT=(196,190,178)
def spaced(d,y,t,f,c,sp=0):
    w=sum(d.textlength(ch,font=f) for ch in t)+sp*(len(t)-1); x=(W-w)/2
    for ch in t: d.text((x,y),ch,font=f,fill=c); x+=d.textlength(ch,font=f)+sp
def layer(fn,blur=True):
    im=Image.new('RGBA',(W,H),(0,0,0,0)); fn(ImageDraw.Draw(im)); a=np.asarray(im).astype(np.float32)/255
    return a[...,:3]*a[...,3:]*255, a[...,3:]
def ctr(d,y,t,f,c): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=c)
# ---- background: midnight gradient + vignette (static) and a drifting warm spotlight (per frame, low res)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); yy/=H; xx/=W
BG=np.dstack([10+8*yy, 13+9*yy, 24+12*yy]).astype(np.float32)
VIG=np.clip(1-0.55*((xx-0.5)**2*1.6+(yy-0.5)**2*2.2),0.35,1)[...,None].astype(np.float32)
sy,sx=np.mgrid[0:270,0:480].astype(np.float32)
def spot(t):
    cx=240+130*np.sin(t*0.11); cy=120+30*np.sin(t*0.07+1)
    g=np.exp(-(((sx-cx)/210)**2+((sy-cy)/150)**2))
    return cv2.resize(g,(W,H))[...,None]
WARM=np.array([70,52,26],np.float32)
# ---- frame border with corner accents (drawn on in the opening)
def border_mask(p):        # p 0..1 progress of the draw-on
    im=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); m=56; L=2*(W-2*m)+2*(H-2*m); n=p*L
    pts=[(m,m),(W-m,m),(W-m,H-m),(m,H-m),(m,m)]
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        seg=abs(x1-x0)+abs(y1-y0); k=min(1,max(0,n/seg)); n-=seg
        if k>0: d.line([(x0,y0),(x0+(x1-x0)*k,y0+(y1-y0)*k)],fill=110,width=1)
    for cx,cy,sx_,sy_ in ((m,m,1,1),(W-m,m,-1,1),(W-m,H-m,-1,-1),(m,H-m,1,-1)):
        if p>0.95: d.line([(cx,cy+sy_*14),(cx,cy),(cx+sx_*14,cy)],fill=255,width=3)
    return np.asarray(im).astype(np.float32)[...,None]/255
BORDER_FULL=border_mask(1.0)
# ---- static text layers
OPEN_A=layer(lambda d: spaced(d,388,'INSTRUMEN HKBP',font(LORA,104,600),IVORY,14))
OPEN_B=layer(lambda d: (spaced(d,560,'ARANSEMEN ORKESTRA  ·  BUKU ENDE HKBP',font(LORA,30,500),GOLD,7)))
END_A=layer(lambda d: spaced(d,350,'INSTRUMEN HKBP',font(LORA,100,600),IVORY,14))
END_B=layer(lambda d: (ctr(d,520,'Musik orkestra  ·  Samuel Prayoga Tampubolon',font(LORA,36,500),SOFT),
                       ctr(d,600,'Subscribe untuk aransemen Buku Ende lainnya',font(LORAI,40,500),GOLD)))
# narrative: why these instrumental arrangements are made (no song titles -- the channel keeps growing)
NARR=['Buku Ende adalah kidung jemaat HKBP|yang kita nyanyikan di gereja dan di rumah.',
      'Di Buku Logu, nadanya ditulis dalam notasi angka|untuk empat suara: sopran, alto, tenor, dan bas.',
      'Aransemen di channel ini disusun|dari notasi empat suara tersebut.',
      'Harmoninya tetap mengikuti Buku Logu;|orkestra memberi warna pada setiap suara.',
      'Nada dasar dan birama yang tertera di awal video|sama dengan yang tertulis di Buku Logu.',
      'Lirik ditampilkan lengkap,|supaya dapat dinyanyikan bersama.',
      'Untuk menemani saat teduh,|ibadah keluarga, dan latihan bernyanyi.',
      'Semoga menjadi berkat.|Soli Deo Gloria.']
NT0=7.0; NT1=TOT-11.4; ND=(NT1-NT0)/len(NARR)
CH=[]
for i,txt in enumerate(NARR):
    def dr(d,txt=txt):
        ls=txt.split('|'); f=font(LORA,72 if len(ls)>1 else 96,500); y0=440-(len(ls)-1)*52
        for j,l in enumerate(ls): ctr(d,y0+j*104,l,f,IVORY)
    CH.append(layer(dr))
# ---- spectrum (fine gold bars) from the medley audio
AU,SR=sf.read('medley.wav',dtype='float32'); MONO=AU.mean(1)
NB=64; EDGES=np.geomspace(60,9000,NB+1); WIN=np.hanning(4096).astype(np.float32); PREV=[np.zeros(NB)]
def bars(t):
    c=int(t*SR); seg=MONO[max(0,c-2048):c+2048]
    if len(seg)<4096: seg=np.pad(seg,(0,4096-len(seg)))
    sp=np.abs(np.fft.rfft(seg*WIN)); fr=np.fft.rfftfreq(4096,1/SR)
    v=np.array([sp[(fr>=a)&(fr<b)].mean() if np.any((fr>=a)&(fr<b)) else 0 for a,b in zip(EDGES,EDGES[1:])])
    v=np.clip((20*np.log10(v+1e-6)+22)/42,0,1)**1.3
    return v
def ease(u): u=np.clip(u,0,1); return u*u*(3-2*u)
def wipe(L,u,soft=120):     # left->right reveal with a soft edge
    if u<=0: return None
    if u>=1: return L
    x=np.arange(W,dtype=np.float32); edge=-soft+(W+2*soft)*ease(u)
    m=np.clip((edge-x)/soft,0,1)[None,:,None]
    return (L[0]*m, L[1]*m)
def fadein(t,a,d=0.9): return float(ease((t-a)/d))
def frame(k):
    t=k/FPS
    img=BG+spot(t)*WARM; img=img*VIG
    def put(L,al,dy=0):
        nonlocal img
        if L is None or al<=0: return
        c,a=L
        if dy: c=np.roll(c,int(dy),0); a=np.roll(a,int(dy),0)
        img=img*(1-a*al)+c*al
    # border: draws on 0.3-2.3 s, fades with the whole picture
    bp=ease((t-0.3)/2.0); bm=BORDER_FULL if bp>=1 else border_mask(bp)
    img=img*(1-bm*0.85)+np.array(GOLD,np.float32)*bm*0.85
    # opening
    oa=fadein(t,0.9,1.4)*(1-fadein(t,5.6,0.9))
    if oa>0:
        put(OPEN_A,oa,dy=int(14*(1-fadein(t,0.9,1.6))))
        w=ease((t-1.6)/1.2)*(1-fadein(t,5.6,0.9)); hw=int(260*w)
        if hw>0: img[536:538,W//2-hw:W//2+hw]=img[536:538,W//2-hw:W//2+hw]*0.2+np.array(GOLD)*0.8
        put(OPEN_B,fadein(t,2.2,1.0)*(1-fadein(t,5.6,0.9)))
    # narrative sentences: soft wipe in, hold, fade out; a short gold rule under each
    for i,L in enumerate(CH):
        a=NT0+i*ND; b=a+ND
        if not (a-0.1<=t<=b+0.1): continue
        out=1-fadein(t,b-1.0,0.9)
        put(wipe(L,(t-a)/1.6),out)
        w=ease((t-a-1.2)/1.0)*out; hw=int(120*w)
        if hw>0: img[668:670,W//2-hw:W//2+hw]=img[668:670,W//2-hw:W//2+hw]*0.2+np.array(GOLD)*0.8
    # transition sweep: a thin gold line crossing the frame at each chapter change
    for i_ in range(1,len(CH)):
        u=(t-(NT0+i_*ND-0.45))/0.9
        if 0<u<1:
            x=int(-200+(W+400)*ease(u)); x0=max(0,x-260); x1=min(W,x)
            if x1>x0:
                g=np.linspace(0,1,x1-x0)[None,:,None]
                img[760:762,x0:x1]=img[760:762,x0:x1]*(1-g*0.9)+np.array(GOLD)*g*0.9
    # end card
    ea=fadein(t,TOT-10.6,1.4)
    if ea>0:
        put(END_A,ea,dy=int(12*(1-ea)))
        w=ease((t-TOT+9.6)/1.2); hw=int(260*w)
        if hw>0: img[498:500,W//2-hw:W//2+hw]=img[498:500,W//2-hw:W//2+hw]*0.2+np.array(GOLD)*0.8
        put(END_B,fadein(t,TOT-9.0,1.2))
    # spectrum line (bottom), quiet in opening/end
    v=bars(t); PREV[0]=0.6*PREV[0]+0.4*v; v=PREV[0]
    sal=0.85*fadein(t,1.5,1.5)*(1-fadein(t,TOT-3,2))
    if sal>0:
        bw=10; gap=6; tw=NB*(bw+gap)-gap; x0=(W-tw)//2; base=930
        lay=np.zeros((H,W),np.float32)
        for j in range(NB):
            h=int(4+70*v[j]); x=x0+j*(bw+gap); cv2.rectangle(lay,(x,base-h),(x+bw-1,base),1.0,-1)
        lay=lay[...,None]*sal*0.8
        img=img*(1-lay)+np.array(GOLD,np.float32)*lay
    img*=fadein(t,0.0,0.8)*(1-fadein(t,TOT-1.6,1.5))
    img+=np.random.default_rng(k).normal(0,1.6,(H//2,W//2)).repeat(2,0).repeat(2,1)[...,None]
    return np.clip(img,0,255).astype(np.uint8)
a0,a1,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
    '-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
for k in range(a0,a1): p.stdin.write(frame(k).tobytes())
p.stdin.close(); sys.exit(p.wait())
