from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
G='/usr/share/fonts/truetype/google-fonts/'
def font(p,s,w): f=ImageFont.truetype(G+p,s); f.set_variation_by_axes([w]); return f
W,H=1280,720; im=ImageEnhance.Color(Image.open('thumb_bg.png').convert('RGB')).enhance(1.08); a=np.asarray(im).astype(np.float32)
xx=np.arange(W)[None,:,None]; t=np.clip((800-xx)/170,0,1); dk=t*t*(3-2*t); a=a*(1-dk)+np.array([14,24,46])*dk*(1+.35*(1-np.linspace(0,1,H)[:,None,None]))
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(242,208,134,255); WHITE=(250,246,238,255); f=font('Lora-Variable.ttf',112,700)
d.text((60,165),'BUKU ENDE 9  ·  BUKU LOGU 110',font=font('Lora-Variable.ttf',31,650),fill=GOLD)
d.text((55,215),'Hupuji',font=f,fill=WHITE); d.text((55,335),'Holong Ni',font=f,fill=WHITE)
d.line([(62,506),(232,506)],fill=GOLD,width=4); d.text((60,526),'Instrumen Orkestra',font=font('Lora-Italic-Variable.ttf',42,600),fill=WHITE)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*.75)).filter(ImageFilter.GaussianBlur(8)))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay); im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 9 - Hupuji Holong Ni BL 110 - Thumbnail.jpg',quality=93)
