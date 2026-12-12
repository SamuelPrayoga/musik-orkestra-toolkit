# Lyric video: Buku Ende HKBP No. 615 "Tarbege Surusuruan Marende" (BL 615), orchestra, 5 stanzas with interludes.
# Whole stanza on screen; the current line is bright and the word being played is gold (karaoke-style).
import numpy as np, subprocess, sys, os, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import soundfile as sf
from scipy.signal import stft
D=os.path.dirname(os.path.abspath(__file__)); W,H=1920,1080; FPS=30
AUDIO=sys.argv[1] if len(sys.argv)>1 else f'{D}/audio.wav'
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'; LORAI='/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def font(p,s,w):
    f=ImageFont.truetype(p,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
WHITE=(250,247,240); GOLD=(233,202,138); SOFT=(206,208,214)
TM=json.load(open(f'{D}/times.json')); DL=TM.get('DL'); LY={int(k):v for k,v in TM['LY'].items()}; WT={int(k):v for k,v in TM['WT'].items()}; VT={n:[l[0] for l in WT[n]] for n in WT}
T_CLOSE=TM['fin']-0.4; END=float(os.environ.get('END','291.83')); PRE=TM['music']
EV=[]
EV.append((PRE,('title',0,0)))
for t_ in TM['inter']: EV.append((t_-0.4,('inter',0,0)))
for t_ in TM.get('musik',[]): EV.append((t_-0.4,('musik',0,0)))        # music-only stanza (before the drums)
for n in VT:
    for i,t in enumerate(VT[n]): EV.append((t-0.4,('v',n,i)))
EV.append((T_CLOSE,('close',0,0))); EV.sort()
def state_at(t):
    st=('pre',0,0)
    for t0,s_ in EV:
        if t>=t0: st=s_
    return st
# ---- background: the photo, 16:9, evenly darkened, gentle warmth, a touch of blur only behind text
# the photo is 3:2: show the whole church at full height in the middle, the sides filled with the same photo
# blown up, blurred and darker, blended with a soft edge (no hard pillarbox)
src=Image.open(f'{D}/church_x4.png').convert('RGB'); CW,CH=int(W*1.08),int(H*1.08)
side=src.resize((CW,CW),Image.LANCZOS).crop((0,(CW-CH)//2,CW,(CW-CH)//2+CH)).filter(ImageFilter.GaussianBlur(28))
side=ImageEnhance.Brightness(side).enhance(0.72)
FW=int(CH*src.size[0]/src.size[1]); fg=src.resize((FW,CH),Image.LANCZOS); x0f=(CW-FW)//2
m=np.ones((CH,FW),np.float32); fe=110; r=np.clip(np.arange(FW)/fe,0,1); m*=r[None,:]; m*=r[::-1][None,:]
ph=side.copy(); ph.paste(fg,(x0f,0),Image.fromarray((m*255).astype(np.uint8)))
def grade(im,dark):
    a=np.asarray(ImageEnhance.Color(im).enhance(0.85)).astype(np.float32)
    a=a*(1-dark)+np.array([14,16,24],np.float32)*dark
    yy=np.linspace(-1,1,a.shape[0])[:,None,None]; xx=np.linspace(-1,1,a.shape[1])[None,:,None]
    a*=np.clip(1-0.28*(xx**2+yy**2),0.6,1)
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
BG_LIGHT=grade(ph,0.48); BG_TEXT=grade(ph.filter(ImageFilter.GaussianBlur(3)),0.60)   # bright white church: a little darker behind the text
def bg(t,textual):
    z=1.0+0.06*t/END; cw,chh=int(W*1.08/z),int(H*1.08/z); x0=int((W*1.08-cw)*(0.5+0.25*np.sin(t/40))); y0=int((H*1.08-chh)*0.5)
    src=BG_TEXT if textual else BG_LIGHT
    return src.crop((x0,y0,x0+cw,y0+chh)).resize((W,H),Image.BILINEAR)
# ---- text layers (RGBA), one per state
def shadowed(draw_fn):
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(lay))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*0.55))); sh=sh.filter(ImageFilter.GaussianBlur(6))
    out=Image.new('RGBA',(W,H),(0,0,0,0)); out.alpha_composite(sh,(2,3)); out.alpha_composite(lay); return out
def center(d,y,t,f,fill):
    wd=d.textlength(t,font=f); d.text(((W-wd)/2,y),t,font=f,fill=fill)
def layer(state,n,idx,w=-1):
    def dr(d):
        if state=='title':
            center(d,350,'BUKU ENDE 615  ·  BUKU LOGU 615',font(LORA,38,600),GOLD+(255,))
            center(d,410,'Tarbege Surusuruan Marende',font(LORA,96,700),WHITE+(255,))
            center(d,580,'Instrumen orkestra',font(LORAI,40,500),SOFT+(255,))
            center(d,680,'HKBP Sipintupintu Ress. Pohan Julu Pariksabungan',font(LORAI,32,500),SOFT+(230,))
        elif state=='pre':
            center(d,300,'BUKU ENDE 615  ·  BUKU LOGU 615',font(LORA,38,600),GOLD+(255,))
            center(d,360,'Tarbege Surusuruan Marende',font(LORA,96,700),WHITE+(255,))
            f=font(LORA,44,500); y=560
            for lab,val in (('Nada dasar','Do = G'),('Birama · Tempo','4/4 · Andante')):
                wl=d.textlength(lab,font=f); d.text((W/2-24-wl,y),lab,font=f,fill=SOFT+(255,)); d.text((W/2+24,y),val,font=f,fill=WHITE+(255,)); y+=70
            d.line([(W/2,560),(W/2,560+70+50)],fill=GOLD+(180,),width=2)
        elif state=='v':
            if not TM.get('nohead'): center(d,190,f'Ayat {n}',font(LORA,42,600),GOLD+(255,))
            nl=len(LY[n]); LS=105 if nl<=4 else 90; y=int(540-nl*LS/2) if nl<=4 else 272
            f=font(LORA,58 if nl<=4 else 54,500)
            while max(d.textlength(l,font=f) for l in LY[n])>W-220: f=font(LORA,f.size-2,500)
            di=DL[idx] if DL else idx                # the repeated lines (bars 9-16 again) light up lines 3-4 again
            for i,l in enumerate(LY[n]):
                if i!=di or w<0:
                    center(d,y,l,f,WHITE+(255 if i==di else 140,))
                else:                                    # karaoke: sung words white, current word gold, coming words softer
                    words=l.split(' '); x=(W-d.textlength(l,font=f))/2; sp=d.textlength(' ',font=f)
                    for j,wd in enumerate(words):
                        col=GOLD+(255,) if j==w else WHITE+(255,) if j<w else WHITE+(205,)
                        d.text((x,y),wd,font=f,fill=col); x+=d.textlength(wd,font=f)+sp
                y+=LS
        elif state=='inter':
            center(d,470,'Interlude',font(LORAI,84,500),WHITE+(255,))
        elif state=='musik':
            center(d,470,'Musik',font(LORAI,84,500),WHITE+(255,))
        else:
            center(d,420,'Tarbege Surusuruan Marende',font(LORA,80,700),WHITE+(255,))
            center(d,540,'Buku Ende 615  ·  Buku Logu 615',font(LORA,38,600),GOLD+(255,))
            center(d,640,'HKBP Sipintupintu Ress. Pohan Julu Pariksabungan',font(LORAI,32,500),SOFT+(230,))
    return shadowed(dr)
def _cap(d):
    f=font(LORAI,26,500); d.text((48,36),'HKBP Sipintupintu Ress. Pohan Julu Pariksabungan',font=f,fill=SOFT+(205,))
CAP=shadowed(_cap)
from collections import OrderedDict
LAYERS=OrderedDict()
def get_layer(st):
    if st not in LAYERS:
        LAYERS[st]=layer(*st)
        while len(LAYERS)>8: LAYERS.popitem(last=False)
    return LAYERS[st]
def word_at(st,t):
    if st[0]!='v': return -1
    ts=WT[st[1]][st[2]]; w=0
    for j,t0 in enumerate(ts):
        if t>=t0-0.05: w=j
    return w
# ---- stereo meter (left channel bars grow to the left of centre, right channel to the right)
x,sr=sf.read(AUDIO,dtype='float32',always_2d=True); NB=34
def bands(ch):
    hop=sr//FPS; f,t,Z=stft(ch,sr,nperseg=4096,noverlap=4096-hop,boundary=None,padded=False); M=np.abs(Z)
    e=np.geomspace(50,9000,NB+1); out=np.stack([M[(f>=e[i])&(f<e[i+1])].mean(0) for i in range(NB)],1)
    return 20*np.log10(out+1e-7)
BL,BR=bands(x[:,0]),bands(x[:,1]); allv=np.concatenate([BL,BR]); lo,hi=np.percentile(allv,25),np.percentile(allv,99.5)
def norm(b):
    v=np.clip((b-lo)/(hi-lo),0,1); s=np.zeros_like(v)
    for k in range(len(v)): s[k]=v[k] if k==0 else np.maximum(v[k],s[k-1]*0.86)
    return s
BL,BR=norm(BL),norm(BR)
def meter(img,k):
    d=ImageDraw.Draw(img,'RGBA'); y=H-58; bw=8; gap=5
    for side,B in ((-1,BL),(1,BR)):
        v=B[min(k,len(B)-1)]
        for i in range(NB):
            hgt=4+40*v[i]**1.3; x0=W/2+side*(14+i*(bw+gap))+(0 if side>0 else -bw)
            a=int(110+120*v[i]); col=GOLD+(a,) if i<NB*0.65 else SOFT+(a,)
            d.rounded_rectangle([x0,y-hgt,x0+bw,y],radius=3,fill=col)
            d.rounded_rectangle([x0,y+5,x0+bw,y+5+hgt*0.3],radius=3,fill=col[:3]+(int(a*0.3),))
# ---- render a frame range (so several processes can share the work)
def render(k0,k1,out):
    p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
                        '-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',out],stdin=subprocess.PIPE)
    XF=0.8
    for k in range(k0,k1):
        t=k/FPS; st=state_at(t); prev=state_at(t-XF)
        textual=st[0] not in ('title',)
        fr=bg(t,textual).convert('RGBA')
        if st!=prev:                                     # crossfade text when the line or the section changes
            # find when the change happened
            tc=t
            while state_at(tc-1/FPS)==st and tc>t-XF: tc-=1/FPS
            a=np.clip((t-tc)/XF,0,1)
            L1=get_layer(prev+(len(WT[prev[1]][prev[2]])-1,)) if prev[0]=='v' else get_layer(prev); L2=get_layer(st+(word_at(st,t),)) if st[0]=='v' else get_layer(st)
            fr=Image.alpha_composite(fr,Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),L1,1-a) if a<1 else Image.new('RGBA',(W,H),(0,0,0,0)))
            fr=Image.alpha_composite(fr,Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),L2,a))
        else:
            fr=Image.alpha_composite(fr,get_layer(st+(word_at(st,t),)) if st[0]=='v' else get_layer(st))
        if t>=PRE: meter(fr,k)
        if PRE+3<t<T_CLOSE: fr.alpha_composite(CAP)
        g=1.0
        if t<0.5: g=t/0.5
        if t>END-2.5: g=max(0,(END-t)/2.5)
        arr=np.asarray(fr.convert('RGB'))
        if g<1: arr=(arr*g).astype(np.uint8)
        p.stdin.write(arr.tobytes())
    p.stdin.close(); assert p.wait()==0
if __name__=='__main__':
    k0,k1,out=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    render(k0,k1,out); print('ok',out)
