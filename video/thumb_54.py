# Jalankan dari folder video lagu (berisi src.jpg).  Thumbnail BE 54: foto penuh selebar bingkai (gereja di kanan), judul di kiri di atas langit, gelap halus tanpa panel.
import sys; sys.argv=['x']; import cv2,numpy as np
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"thumbs_baru.py")).read().split("O='/mnt")[0])
P=cv2.imread('src.jpg'); h,w=P.shape[:2]; k=W/w; F=cv2.resize(P,(W,int(h*k)),interpolation=cv2.INTER_AREA); o=F[40:40+H]
im=ImageEnhance.Color(Image.fromarray(cv2.cvtColor(o,cv2.COLOR_BGR2RGB))).enhance(1.05); a=np.asarray(im).astype(np.float32)
xx=np.linspace(0,1,W)[None,:,None]; t=np.clip((.62-xx)/.30,0,1); dk=t*t*(3-2*t)*.66; a=a*(1-dk)+np.array([10,18,40])*dk
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(242,208,134,255); WHITE=(250,246,238,255); X=70; l1,l2='Sonang ni','Borngin na I'; sz=112
while max(d.textlength(l,font=font('Lora-Variable.ttf',sz,700)) for l in(l1,l2))>600: sz-=2
f=font('Lora-Variable.ttf',sz,700); fn=font('Lora-Variable.ttf',31,650); fi=font('Lora-Italic-Variable.ttf',42,600); g=int(sz*1.10)
b2=d.textbbox((0,0),l2,font=f); hb=48+g+b2[3]+34+4+20+52; y=(H-hb)//2-6
d.text((X,y),'BUKU ENDE 54  ·  BUKU LOGU 64',font=fn,fill=GOLD); d.text((X-4,y+48),l1,font=f,fill=WHITE); d.text((X-4,y+48+g),l2,font=f,fill=WHITE)
yl=y+48+g+b2[3]+34; d.line([(X+2,yl),(X+172,yl)],fill=GOLD,width=4); d.text((X,yl+20),'Instrumen Orkestra',font=fi,fill=WHITE)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*.75)).filter(ImageFilter.GaussianBlur(8)))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay); im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 54 - Sonang ni Borngin na I BL 64 - Thumbnail.jpg',quality=93)
