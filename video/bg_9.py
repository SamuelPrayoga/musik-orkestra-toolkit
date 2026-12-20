# Foto Samuel sudah 16:9 dan besar: dipakai utuh.  Thumbnail: foto digeser ke kanan, sisi kiri tertutup bidang gelap untuk judul.
import cv2, numpy as np
a=cv2.imread('/mnt/user-data/uploads/cc53ea34-image.png'); h,w=a.shape[:2]; c=int(round(w*9/16)); y=max(0,(h-c)//2); a=a[y:y+c]
cv2.imwrite('wide.png',cv2.resize(a,(2112,1188),interpolation=cv2.INTER_AREA)); t=cv2.resize(a,(1280,720),interpolation=cv2.INTER_AREA)
o=np.zeros_like(t); o[:,310:]=t[:,:970]; cv2.imwrite('thumb_bg.png',o)
