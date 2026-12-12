from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'; LORAI='/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def font(p,s,w):
    f=ImageFont.truetype(p,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
W,H=1280,720
im=Image.open('church_x4.png').convert('RGB')
w,h=im.size; ch=int(w*9/16); y0=max(0,(h-ch)//2)
im=im.crop((0,y0,w,y0+ch)).resize((W,H),Image.LANCZOS); im=ImageEnhance.Color(im).enhance(1.05)
a=np.asarray(im).astype(np.float32)
xx=np.linspace(0,1,W)[None,:,None]; dk=np.clip(1-xx/0.42,0,1)**1.2*0.8
a=a*(1-dk)+np.array([22,26,40])*dk
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(232,200,130,255); WHITE=(250,246,238,255); SOFT=(225,225,232,255)
X=44
d.text((X,196),'BUKU ENDE 615  ·  BUKU LOGU 615',font=font(LORA,22,600),fill=GOLD)
f=font(LORA,60,700)
for i,t in enumerate(('Tarbege','Surusuruan','Marende')): d.text((X-4,232+i*72),t,font=f,fill=WHITE)
d.line([(X+2,465),(X+162,465)],fill=GOLD,width=3)
d.text((X,485),'Instrumen Orkestra',font=font(LORAI,30,500),fill=SOFT)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*0.6))); sh=sh.filter(ImageFilter.GaussianBlur(7))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay)
im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 615 - Tarbege Surusuruan Marende | BL 615 - Thumbnail.jpg',quality=93)
im.convert('RGB').resize((960,540)).save('/home/claude/thumb.jpg')
