# Lyric video stills for BE 590 "Advent": 1920x1080, deep Advent purple, four candles (stanza n lights n candles).
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np, os
W,H=1920,1080; OUT=os.path.dirname(os.path.abspath(__file__))
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'; LORAI='/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def font(path,size,wght):
    f=ImageFont.truetype(path,size)
    try: f.set_variation_by_axes([wght])
    except Exception: pass
    return f
LY={1:["Advent i do di tingki on na marsaringar di tano on.","Ingkon rade oroan i managam Sipalua i.","Advent, Advent, na ro ma Tuhan i, antong tagam ma."],
    2:["Advent, gok olopolop do di langit ni parlangitan i.","Mandok na ro ma Tuhan i manopot huriaNa i.","Advent, Advent, na ro ma Tuhan i, antong tagam ma."],
    3:["Advent di tonga borngin do, dungo so tung laos tarpodom ho.","Tompu so panagaman do songon panangko borngin ro.","Advent, Advent, na ro ma Tuhan i, antong tagam ma."],
    4:["Advent, Advent, Advent, Advent, martua do oroanNa i.","Na bisuk na marroha i marulos hatigoran i.","Advent, Advent, na ro ma Tuhan i, antong tagam ma."]}
GOLD=(232,196,120); CREAM=(246,238,222); MUTED=(196,178,206)
def background(lit):
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    top=np.array([34,18,52],np.float32); bot=np.array([14,8,24],np.float32)
    t=(y/H)[...,None]; img=top*(1-t)+bot*t
    # warm glow rising from the candles
    g=np.exp(-(((x-W/2)/(W*0.42))**2+((y-(H-150))/(H*0.38))**2))[...,None]
    img+=np.array([90,52,20],np.float32)*g*(0.35+0.16*lit)
    vig=1-0.45*(((x-W/2)/(W*0.75))**2+((y-H/2)/(H*0.85))**2)
    img*=np.clip(vig,0.45,1)[...,None]
    return Image.fromarray(np.clip(img,0,255).astype(np.uint8)).convert('RGBA')
def candles(im,lit):
    d=ImageDraw.Draw(im); glow=Image.new('RGBA',(W,H),(0,0,0,0)); gd=ImageDraw.Draw(glow)
    cols=[(110,58,140),(110,58,140),(198,120,160),(110,58,140)]     # three violet, the third (Gaudete) rose
    cx0=W/2-3*70; base=H-70; hts=[150,128,106,84]
    for i in range(4):
        cx=cx0+i*140; h=hts[i]; top=base-h
        d.rounded_rectangle([cx-22,top,cx+22,base],radius=6,fill=cols[i]+(255,))
        d.rectangle([cx-22,top,cx-12,base],fill=tuple(min(255,c+28) for c in cols[i])+(255,))
        d.line([cx,top-14,cx,top],fill=(40,30,30,255),width=3)
        if i<lit:
            gd.ellipse([cx-70,top-120,cx+70,top+20],fill=(255,190,90,90))
            d.ellipse([cx-11,top-48,cx+11,top-10],fill=(255,206,120,255)); d.ellipse([cx-5,top-34,cx+5,top-14],fill=(255,248,225,255))
    glow=glow.filter(ImageFilter.GaussianBlur(28))
    return Image.alpha_composite(glow,im) if False else Image.alpha_composite(im,glow)
def center(d,y,txt,f,fill):
    w=d.textlength(txt,font=f); d.text(((W-w)/2,y),txt,font=f,fill=fill)
def frame(kind,n=0):
    lit=4 if kind in('title','end') else n
    im=candles(background(lit),lit); d=ImageDraw.Draw(im)
    if kind=='title':
        center(d,250,'BE 590',font(LORA,44,600),GOLD)
        center(d,320,'Advent',font(LORA,150,600),CREAM)
        center(d,520,'Orkestra · Es = Do · 3/4',font(LORAI,42,400),MUTED)
    elif kind=='end':
        center(d,330,'Na ro ma Tuhan i,',font(LORAI,76,500),CREAM)
        center(d,430,'antong tagam ma.',font(LORAI,76,500),CREAM)
        center(d,580,'BE 590 · Advent',font(LORA,40,600),GOLD)
    else:
        center(d,150,f'Ayat {n}',font(LORA,46,600),GOLD)
        d.line([W/2-60,222,W/2+60,222],fill=GOLD+(200,),width=2)
        f=font(LORA,60,500); y=300
        for i,l in enumerate(LY[n]):
            ff=f if i<2 else font(LORAI,60,500)
            while d.textlength(l,font=ff)>W-200: ff=font(LORA if i<2 else LORAI,ff.size-2,500)
            center(d,y,l,ff,CREAM if i<2 else GOLD); y+=120
    return im.convert('RGB')
if __name__=='__main__':
    frame('title').save(f'{OUT}/s0.png')
    for n in range(1,5): frame('verse',n).save(f'{OUT}/s{n}.png')
    frame('end').save(f'{OUT}/s5.png')
    print('ok')
