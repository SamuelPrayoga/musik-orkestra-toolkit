# Jalankan dari folder video lagu (berisi src.jpg).  Thumbnail BE 684: foto penuh (menara di kiri), judul di kanan di atas langit + baris kredit syair/lagu/aransemen.
import sys; sys.argv=['x']; import cv2,numpy as np
src=open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"thumbs_baru.py")).read().split("O='/mnt")[0]
src=src.replace("hb=48+g+b2[3]+34+4+20+52","hb=48+g+b2[3]+34+4+20+52+54").replace("d.text((X,yl+20),'Instrumen Orkestra',font=fi,fill=WHITE)",
 "d.text((X,yl+20),'Instrumen Orkestra',font=fi,fill=WHITE); fc=font('Lora-Variable.ttf',21,560); d.text((X,yl+86),'Syair: James Rowe  ·  Lagu: Howard E. Smith',font=fc,fill=(238,234,226,255)); d.text((X,yl+114),'Arr. Samuel Prayoga Tampubolon',font=fc,fill=GOLD)")
src=src.replace("t=np.clip((xx-.40)/.16,0,1); dk=t*t*(3-2*t)*.72","t=np.clip((xx-.26)/.38,0,1); dk=t*t*(3-2*t)*.70"); assert "(xx-.26)" in src
assert src.count('Syair')==1; exec(src)
P=cv2.imread('src.jpg'); h,w=P.shape[:2]; F=cv2.resize(P,(W,int(h*W/w)),interpolation=cv2.INTER_AREA); o=F[40:40+H]
thumb(o,'BUKU ENDE 684  ·  BUKU LOGU 684','Lea','Situtu','/mnt/user-data/outputs/Buku Ende HKBP No. 684 - Lea Situtu BL 684 - Thumbnail.jpg')
