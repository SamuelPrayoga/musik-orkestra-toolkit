from PIL import Image,ImageDraw,ImageFont,ImageFilter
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
xx=np.linspace(0,1,W)[None,:,None]; yy=np.linspace(0,1,H)[:,None,None]
dk=np.clip((xx-0.40)/0.6,0,1)**1.1*np.clip(1-(yy-0.35)/0.5,0,1)*0.70
a=a*(1-dk)+np.array([16,24,44])*dk
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(236,204,134,255); WHITE=(252,248,240,255); SOFT=(228,230,238,255)
X=W-60
def r(y,t,f,fill): d.text((X-d.textlength(t,font=f),y),t,font=f,fill=fill)
r(70,'BUKU ENDE 605  ·  BUKU LOGU 605',font(LORA,28,600),GOLD)
f=font(LORA,100,700); r(115,'Las ma',f,WHITE); r(222,'Roham',f,WHITE)
d.line([(X-160,352),(X,352)],fill=GOLD,width=3)
r(372,'Instrumen Orkestra',font(LORAI,36,500),SOFT)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*0.6))); sh=sh.filter(ImageFilter.GaussianBlur(7))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay)
im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 605 - Las ma Roham | BL 605 - Thumbnail.jpg',quality=93)
