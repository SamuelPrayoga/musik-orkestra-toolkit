# Thumbnail gaya BE 44: foto penuh selebar bingkai, gereja di kiri, sisi kosong diisi foto yang sama diperbesar + diburamkan; judul besar di kanan di atas gelap halus (tanpa panel).
import cv2, numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
G='/usr/share/fonts/truetype/google-fonts/'
def font(p,s,w): f=ImageFont.truetype(G+p,s); f.set_variation_by_axes([w]); return f
W,H=1280,720
def bg(P,cfrac,cx=360,landscape=False):
    h,w=P.shape[:2]; k=H/h if not landscape else max(W/w,H/h); F=cv2.resize(P,(int(w*k),int(h*k)),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); F=F[(F.shape[0]-H)//2:(F.shape[0]-H)//2+H]
    s=max(W/w,H/h)*1.15; B=cv2.resize(cv2.resize(P,(max(1,w//5),max(1,h//5)),interpolation=cv2.INTER_AREA),(int(w*s),int(h*s)),interpolation=cv2.INTER_LINEAR); B=cv2.GaussianBlur(B,(0,0),16)
    bx=int(min(max(cfrac*B.shape[1]-cx,0),B.shape[1]-W)); by=(B.shape[0]-H)//2; out=cv2.convertScaleAbs(B[by:by+H,bx:bx+W],alpha=.85)
    fw=F.shape[1]; x0=int(cx-cfrac*fw); a,b=max(0,x0),min(W,x0+fw); m=np.ones(fw,np.float32); e=110
    if x0>0: m[:e]=np.linspace(0,1,e)
    if x0+fw<W: m[-e:]=np.linspace(1,0,e)
    m=m[a-x0:b-x0][None,:,None]; out[:,a:b]=(F[:,a-x0:b-x0]*m+out[:,a:b]*(1-m)).astype(np.uint8); return out
def thumb(o,num,l1,l2,out):
    im=ImageEnhance.Color(Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGR2RGB))).enhance(1.08); a=np.asarray(im).astype(np.float32)
    xx=np.linspace(0,1,W)[None,:,None]; t=np.clip((xx-.40)/.16,0,1); dk=t*t*(3-2*t)*.72; a=a*(1-dk)+np.array([12,20,42])*dk
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
    GOLD=(242,208,134,255); WHITE=(250,246,238,255); X=628; sz=104
    while max(d.textlength(l,font=font('Lora-Variable.ttf',sz,700)) for l in(l1,l2))>W-X-36: sz-=2
    f=font('Lora-Variable.ttf',sz,700); fn=font('Lora-Variable.ttf',31,650); fi=font('Lora-Italic-Variable.ttf',42,600); g=int(sz*1.10)
    b2=d.textbbox((0,0),l2,font=f); hb=48+g+b2[3]+34+4+20+52; y=(H-hb)//2-6
    d.text((X,y),num,font=fn,fill=GOLD); d.text((X-4,y+48),l1,font=f,fill=WHITE); d.text((X-4,y+48+g),l2,font=f,fill=WHITE)
    yl=y+48+g+b2[3]+34; d.line([(X+2,yl),(X+172,yl)],fill=GOLD,width=4); d.text((X,yl+20),'Instrumen Orkestra',font=fi,fill=WHITE)
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*.75)).filter(ImageFilter.GaussianBlur(8)))
    im.alpha_composite(sh,(2,4)); im.alpha_composite(lay); im.convert('RGB').save(out,quality=93)
O='/mnt/user-data/outputs/Buku Ende HKBP No. '
P=cv2.imread('video577/x2.png')[20:560]; thumb(bg(P,.463,landscape=True),'BUKU ENDE 577  ·  BUKU LOGU 577','Puji Tuhan','Debata',O+'577 - Puji Tuhan Debata BL 577 - Thumbnail.jpg')
P=cv2.imread('video57/x2.png')[0:1240]; thumb(bg(P,.55),'BUKU ENDE 57  ·  BUKU LOGU 202','Nunga','Jumpang Muse',O+'57 - Nunga Jumpang Muse BL 202 - Thumbnail.jpg')
P=cv2.imread('video58/src.png')[10:736]; thumb(bg(P,.463),'BUKU ENDE 58  ·  BUKU LOGU 23','Martumbur','Tungkotungko',O+'58 - Martumbur Tungkotungko BL 23 - Thumbnail.jpg')
a=cv2.imread('/mnt/user-data/uploads/cc53ea34-image.png'); h,w=a.shape[:2]; c=int(round(w*9/16)); y=max(0,(h-c)//2); thumb(bg(a[y:y+c],.505,landscape=True),'BUKU ENDE 9  ·  BUKU LOGU 110','Hupuji','Holong Ni',O+'9 - Hupuji Holong Ni BL 110 - Thumbnail.jpg')
