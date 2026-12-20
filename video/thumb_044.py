from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
G='/usr/share/fonts/truetype/google-fonts/'
def font(p,s,w): f=ImageFont.truetype(G+p,s); f.set_variation_by_axes([w]); return f
W,H=1280,720; im=ImageEnhance.Color(Image.open('thumb_bg.png').convert('RGB')).enhance(1.08); a=np.asarray(im).astype(np.float32)
xx=np.linspace(0,1,W)[None,:,None]; t=np.clip((xx-.40)/.16,0,1); dk=t*t*(3-2*t)*.74; a=a*(1-dk)+np.array([12,20,42])*dk
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(242,208,134,255); WHITE=(250,246,238,255); X=628; f=font('Lora-Variable.ttf',104,700)
d.text((X,112),'BUKU ENDE 44  ·  BUKU LOGU 206',font=font('Lora-Variable.ttf',31,650),fill=GOLD)
d.text((X-4,160),'Hamuna',font=f,fill=WHITE); d.text((X-4,272),'Na Porsea I',font=f,fill=WHITE)
d.line([(X+2,416),(X+172,416)],fill=GOLD,width=4); d.text((X,436),'Instrumen Orkestra',font=font('Lora-Italic-Variable.ttf',42,600),fill=WHITE)
d.text((X,560),'HKBP Pinangsori',font=font('Lora-Variable.ttf',34,650),fill=GOLD); d.text((X,606),'Ressort Pinangsori Habinsaran',font=font('Lora-Variable.ttf',28,550),fill=WHITE)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*.75)).filter(ImageFilter.GaussianBlur(8)))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay); im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 44 - Hamuna Na Porsea I BL 206 - Thumbnail.jpg',quality=93)
