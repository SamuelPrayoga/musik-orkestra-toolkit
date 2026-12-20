from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
import numpy as np
G='/usr/share/fonts/truetype/google-fonts/'
def font(p,s,w): f=ImageFont.truetype(G+p,s); f.set_variation_by_axes([w]); return f
W,H=1280,720; im=ImageEnhance.Color(Image.open('thumb_bg.png').convert('RGB')).enhance(1.05); a=np.asarray(im).astype(np.float32)
xx=np.linspace(0,1,W)[None,:,None]; dk=np.clip(1-xx/.60,0,1)**.8*.80; a=a*(1-dk)+np.array([12,20,42])*dk
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA'); lay=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(lay)
GOLD=(242,208,134,255); WHITE=(250,246,238,255); f=font('Lora-Variable.ttf',116,700)
d.text((60,170),'BUKU ENDE 424  ·  BUKU LOGU 284',font=font('Lora-Variable.ttf',31,650),fill=GOLD)
d.text((55,222),'Soara',font=f,fill=WHITE); d.text((55,345),'ni Tondi',font=f,fill=WHITE)
d.line([(62,500),(232,500)],fill=GOLD,width=4); d.text((60,522),'Instrumen Orkestra',font=font('Lora-Italic-Variable.ttf',42,600),fill=WHITE)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*.75)).filter(ImageFilter.GaussianBlur(8)))
im.alpha_composite(sh,(2,4)); im.alpha_composite(lay); im.convert('RGB').save('/mnt/user-data/outputs/Buku Ende HKBP No. 424 - Soara ni Tondi BL 284 - Thumbnail.jpg',quality=93)
