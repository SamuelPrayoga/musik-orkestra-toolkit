# Lyric video for Buku Ende HKBP No. 45 "Hosianna! Anak ni Raja David" (BL 73), symphony orchestra, 7 stanzas with interludes.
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
LY={1:["Hosianna! Anak ni,","Raja David ro tu hita.","Baen ture dalanNa i,","asa bongot tu rohanta.","Baen ma gabagaba i,","di Tuhanta na ro i."],
    2:["Hosianna! Ro ma Ho","tu bagasan rohanami.","Na manomunomu Ho","ale Jesus Tuhannami.","Las do rohanami i","molo bongot Ho tusi."],
    3:["Hosianna! Raja ni","hadameon, Ulubalang.","Nasa na binoanMi,","dame dohot hasonangan.","Hami na hinophopMi","do nampuna i sude."],
    4:["Hosianna! Tatap ma","hami na nirajaanMu.","Togu ma tu Debata","hami angka siseanMu.","Sai sungguli hami on","mangoloi hataM tongtong."],
    5:["Hosianna! Saut ma baen","bagabaga ni Jahowa.","Nang buni dope nuaeng","hasangaponMi di jolma.","Angka na porsea i","do mananda gogoMi."],
    6:["Hosianna! Pargogoi","hami sasude o Tuhan.","Asa gabe pangoloi","hami na di pardangolan.","Di hataM na denggan,","i asa pinatulus i."],
    7:["Hosiana! Anak ni","Debata na gabe jolma.","Topot ma huriaMi","asa sai tongtong martua.","Sangap ma di GoarMi","salelenglelengna i."]}
TM=json.load(open(f'{D}/times.json')); VT={int(k):v for k,v in TM['v'].items()}
T_CLOSE=TM['fin']-0.4; END=float(os.environ.get('END','314.67')); PRE=TM['music']
EV=[]
EV.append((PRE,('title',0,0)))
for t_ in TM['inter']: EV.append((t_-0.4,('inter',0,0)))
for n in range(1,8):
    for i,t in enumerate(VT[n]): EV.append((t-0.4,('v',n,i)))
EV.append((T_CLOSE,('close',0,0))); EV.sort()
def state_at(t):
    st=('pre',0,0)
    for t0,s_ in EV:
        if t>=t0: st=s_
    return st
# ---- background: the photo, 16:9, evenly darkened, gentle warmth, a touch of blur only behind text
# the photo is square: show the whole church at full height in the middle, the sides filled with the same photo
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
BG_LIGHT=grade(ph,0.46); BG_TEXT=grade(ph.filter(ImageFilter.GaussianBlur(3)),0.56)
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
def layer(state,n,idx):
    def dr(d):
        if state=='title':
            center(d,350,'BUKU ENDE 45  ·  BUKU LOGU 73',font(LORA,38,600),GOLD+(255,))
            center(d,410,'Hosianna! Anak ni Raja David',font(LORA,112,700),WHITE+(255,))
            center(d,580,'Iringan orkestra · Advent',font(LORAI,40,500),SOFT+(255,))
        elif state=='pre':
            center(d,300,'BUKU ENDE 45  ·  BUKU LOGU 73',font(LORA,38,600),GOLD+(255,))
            center(d,360,'Hosianna! Anak ni Raja David',font(LORA,112,700),WHITE+(255,))
            f=font(LORA,44,500); y=560
            for lab,val in (('Nada dasar','Do = Bes'),('Tempo','Andante')):
                wl=d.textlength(lab,font=f); d.text((W/2-24-wl,y),lab,font=f,fill=SOFT+(255,)); d.text((W/2+24,y),val,font=f,fill=WHITE+(255,)); y+=70
            d.line([(W/2,560),(W/2,560+70+50)],fill=GOLD+(180,),width=2)
        elif state=='v':
            center(d,190,f'Ayat {n}',font(LORA,42,600),GOLD+(255,))
            y=275
            for i,l in enumerate(LY[n]):
                f=font(LORA,58,500)
                if i in(2,4): y+=20                      # gap between the three couplets
                while d.textlength(l,font=f)>W-200: f=font(LORA,f.size-2,500)
                a=255 if i==idx else 150                 # the line being played is bright, the others quieter
                center(d,y,l,f,WHITE+(a,)); y+=92
        elif state=='inter':
            center(d,470,'Interlude',font(LORAI,84,500),WHITE+(255,))
        else:
            center(d,420,'Hosianna! Anak ni Raja David',font(LORA,84,700),WHITE+(255,))
            center(d,540,'Buku Ende 45  ·  Buku Logu 73',font(LORA,38,600),GOLD+(255,))
    return shadowed(dr)
LAYERS={}
def get_layer(st):
    if st not in LAYERS: LAYERS[st]=layer(*st)
    return LAYERS[st]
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
            L1=get_layer(prev); L2=get_layer(st)
            fr=Image.alpha_composite(fr,Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),L1,1-a) if a<1 else Image.new('RGBA',(W,H),(0,0,0,0)))
            fr=Image.alpha_composite(fr,Image.blend(Image.new('RGBA',(W,H),(0,0,0,0)),L2,a))
        else:
            fr=Image.alpha_composite(fr,get_layer(st))
        if t>=PRE: meter(fr,k)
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
