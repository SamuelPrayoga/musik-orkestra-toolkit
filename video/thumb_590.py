# YouTube thumbnail 1920x1080 (HD), BE 590 / BL 590 "Advent": church photo, plain typography in the open sky on the right.
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os, sys
W,H=1920,1080; OUT=os.path.dirname(os.path.abspath(__file__)); SRC=sys.argv[1]
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'
def font(s,w):
    f=ImageFont.truetype(LORA,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
ph=Image.open(SRC).convert('RGB').resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.6,percent=55,threshold=2))
a=np.asarray(ph).astype(np.float32)
yy=np.linspace(0,1,H)[:,None,None]; xx=np.linspace(0,1,W)[None,:,None]
shade=np.clip((xx-0.45)/0.55,0,1)*np.clip(1-((yy-0.38)/0.42)**2,0,1)*0.42      # gentle darkening of the sky behind the text
a=a*(1-shade)+np.array([10,30,70],np.float32)*shade
im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGBA')
txt=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(txt)
R=W-150
lab='BUKU ENDE 590  ·  BUKU LOGU 590'; f1=font(48,600); f2=font(232,700)
w1=d.textlength(lab,font=f1); w2=d.textlength('Advent',font=f2)
d.text((R-w1,300),lab,font=f1,fill=(255,255,255,255))
d.text((R-w2,360),'Advent',font=f2,fill=(255,255,255,255))
d.line([R-140,690,R,690],fill=(255,214,130,255),width=6)
sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(txt.getchannel('A').point(lambda v: int(v*0.45))); sh=sh.filter(ImageFilter.GaussianBlur(10))
sh2=Image.new('RGBA',(W,H),(0,0,0,0)); sh2.paste(sh,(4,6))
im=Image.alpha_composite(Image.alpha_composite(im,sh2),txt)
im.convert('RGB').save(f'{OUT}/BE590_Advent_Thumbnail.jpg',quality=92)
print('ok', os.path.getsize(f'{OUT}/BE590_Advent_Thumbnail.jpg'))
