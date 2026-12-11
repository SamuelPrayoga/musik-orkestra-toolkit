# Lyric video stills + thumbnail for BE 591 / BL 591 "Boru Sion" (Advent): the church photo behind everything,
# graded toward a calm Advent violet and darkened where text sits so the lyrics stay readable.
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np, os
W,H=1920,1080; D=os.path.dirname(os.path.abspath(__file__))
LORA='/usr/share/fonts/truetype/google-fonts/Lora-Variable.ttf'; LORAI='/usr/share/fonts/truetype/google-fonts/Lora-Italic-Variable.ttf'
def font(p,s,w):
    f=ImageFont.truetype(p,s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
CREAM=(250,244,232); GOLD=(236,200,124); LILAC=(214,198,228)
LY={1:["Hosianna di Anak ni Raja Daud, partigor jala parmonang.","Marsurak ma ho boru Sion, Rajam ro manopot ho.","Amen haleluya! Puji, tasomba Raja na sian surgo i.","Puji ma goarNa, Raja si parmonang","Amen, Haleluya! Puji, tasomba Raja ni hadameon i."],
    2:["Hosianna di Anak ni Raja Daud, na ro lao mamboan dame.","Na lambok, na serep roha i, Hosianna ma di ginjang.","Amen haleluya! Puji, tasomba Raja na sian surgo i.","Puji ma goarNa, Raja si parmonang","Amen, Haleluya! Puji, tasomba Raja ni hadameon i."]}
def photo():
    ph=Image.open(f'{D}/church_x4.png').convert('RGB')      # 4x EDSR super-resolution of the supplied photo
    w,h=ph.size; ch=int(w*9/16); y0=int((h-ch)*0.15); ph=ph.crop((0,y0,w,y0+ch))   # 16:9, spires kept
    return ph.resize((W,H),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=1.2,percent=35,threshold=2))
BASE=photo()
def graded(dark,blur=0.0,sat=0.75):
    """Advent grade: lower saturation, violet tint, darkened by `dark` (0..1); optional soft blur behind lyrics"""
    im=BASE.filter(ImageFilter.GaussianBlur(blur)) if blur else BASE
    im=ImageEnhance.Color(im).enhance(sat)
    a=np.asarray(im).astype(np.float32)
    tint=np.array([46,30,70],np.float32)
    a=a*(1-dark)+tint*dark
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    vig=1-0.35*(((x-W/2)/(W*0.7))**2+((y-H/2)/(H*0.8))**2); a*=np.clip(vig,0.55,1)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def center(d,y,t,f,fill):
    w=d.textlength(t,font=f); d.text(((W-w)/2,y),t,font=f,fill=fill)
def shadowed(im,draw_fn):
    """draw text with a soft dark shadow (readability on any part of the photo)"""
    lay=Image.new('RGBA',(W,H),(0,0,0,0)); draw_fn(ImageDraw.Draw(lay))
    sh=Image.new('RGBA',(W,H),(0,0,0,0)); sh.putalpha(lay.getchannel('A').point(lambda v:int(v*0.6))); sh=sh.filter(ImageFilter.GaussianBlur(8))
    out=im.convert('RGBA'); s2=Image.new('RGBA',(W,H),(0,0,0,0)); s2.paste(sh,(2,4)); return Image.alpha_composite(Image.alpha_composite(out,s2),lay).convert('RGB')
def title():
    im=graded(0.58,blur=1.5)
    def dr(d):
        center(d,330,'BUKU ENDE 592   ·   BUKU LOGU 592',font(LORA,40,600),GOLD)
        center(d,400,'Hosianna di Anak ni Raja Daud',font(LORA,104,700),CREAM)
        center(d,580,'Orkestra Instrumental · Advent',font(LORAI,44,500),LILAC)
    return shadowed(im,dr)
def instrumental(label):
    im=graded(0.30)
    def dr(d):
        f=font(LORAI,40,500); t=label; w=d.textlength(t,font=f); d.text((W-w-90,H-110),t,font=f,fill=LILAC)
        d.text((90,H-110),'Boru Sion',font=font(LORA,40,600),fill=CREAM)
    return shadowed(im,dr)
def lyric(n):
    im=graded(0.62,blur=2.5)
    def dr(d):
        center(d,170,f'Ayat {n}',font(LORA,46,600),GOLD)
        d.line([W/2-70,242,W/2+70,242],fill=GOLD+(230,),width=3)
        y=300
        for i,l in enumerate(LY[n]):
            f=font(LORA if i<2 else LORAI,58,500)
            while d.textlength(l,font=f)>W-200: f=font(LORA if i<2 else LORAI,f.size-2,500)
            center(d,y,l,f,CREAM if i<2 else GOLD); y+=118
    return shadowed(im,dr)
def closing():
    im=graded(0.66,blur=2.5)
    lines=['“Hosana bagi Anak Daud,','diberkatilah Dia yang datang dalam nama Tuhan,','hosana di tempat yang mahatinggi!”']
    def dr(d):
        y=300
        for l in lines: center(d,y,l,font(LORAI,60,500),CREAM); y+=95
        center(d,y+40,'Matius 21:9',font(LORA,46,600),GOLD)
        center(d,H-130,'BE 592 · BL 592  —  Hosianna di Anak ni Raja Daud',font(LORA,34,500),LILAC)
    return shadowed(im,dr)
def thumbnail():
    im=graded(0.0,sat=1.0).convert('RGB'); a=np.asarray(im).astype(np.float32)
    xx=np.linspace(0,1,W)[None,:,None]; sh=np.clip(0.95-1.2*xx,0,0.86)       # darker on the left for the text, church clear on the right
    a=a*(1-sh)+np.array([30,18,46],np.float32)*sh; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    def dr(d):
        d.text((110,300),'BUKU ENDE 592   ·   BUKU LOGU 592',font=font(LORA,46,600),fill=GOLD)
        d.text((100,370),'Hosianna di',font=font(LORA,150,700),fill=CREAM); d.text((100,540),'Anak ni Raja Daud',font=font(LORA,112,700),fill=CREAM)
    return shadowed(im,dr)
if __name__=='__main__':
    title().save(f'{D}/s_title.png')
    for n in (1,2): lyric(n).save(f'{D}/s_ly{n}.png')
    closing().save(f'{D}/s_close.png'); thumbnail().save(f'{D}/BE592_Hosianna_Thumbnail.jpg',quality=92)
    print('ok')
