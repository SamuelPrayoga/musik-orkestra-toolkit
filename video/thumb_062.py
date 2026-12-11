from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'; LORAI='/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def font(p,s,w):
    f=ImageFont.truetype(p,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
W,H=1280,720
im=Image.open('church_x4.png').convert('RGB'); w,h=im.size; ch=int(w*9/16)
im=im.crop((0,h-ch,w,h)).resize((W,H),Image.LANCZOS)
a=np.asarray(im).astype(np.float32)
yy=np.linspace(0,1,H)[:,None,None]; xx=np.linspace(-1,1,W)[None,:,None]
dk=0.35*np.clip(1-np.abs(xx)/0.6,0,1)*np.clip(1-yy/0.8,0,1)
a=a*(1-dk)+np.array([12,18,36])*dk
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(236,204,134,255); WHITE=(252,248,240,255); SOFT=(228,230,238,255)
def c(y,t,f,fill): d.text(((W-d.textlength(t,font=f))/2,y),t,font=f,fill=fill)
c(105,'BUKU ENDE 62  ·  BUKU LOGU 172',font(LORA,28,600),GOLD)
c(152,'Halalas ni',font(LORA,96,700),WHITE); c(252,'Roha Godang',font(LORA,96,700),WHITE)
d.line([(W/2-80,378),(W/2+80,378)],fill=GOLD,width=3)
c(396,'Instrumen Orkestra',font(LORAI,36,500),SOFT)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*0.6))); sh=sh.filter(ImageFilter.GaussianBlur(7))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay)
im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 62 - Halalas ni Roha Godang | BL 172 - Thumbnail.jpg',quality=93)
