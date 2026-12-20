# Jalankan dari folder video lagu (berisi src.jpg).  Thumbnail BE 59: foto penuh selebar bingkai (menara di kiri), judul di kanan di atas langit, gelap halus tanpa panel.
import sys; sys.argv=['x']; import cv2,numpy as np
exec(open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"thumbs_baru.py")).read().split("O='/mnt")[0].replace("y=(H-hb)//2-6","y=(H-hb)//2-70"))
P=cv2.imread('src.jpg'); h,w=P.shape[:2]; F=cv2.resize(P,(W,int(h*W/w)),interpolation=cv2.INTER_AREA); o=F[50:50+H]
o=cv2.convertScaleAbs(o,alpha=1.12,beta=6)
thumb(o,'BUKU ENDE 59  ·  BUKU LOGU 34','O Jesuski','Hupuji Ho','/mnt/user-data/outputs/Buku Ende HKBP No. 59 - O Jesuski Hupuji Ho BL 34 - Thumbnail.jpg')
