# Fokus bangunan dan langit: baris 70..340 foto asli (16:9 pas, lapangan paving dibuang), EDSR x2 lalu diperbesar.
import cv2, numpy as np
X=cv2.imread('x2.png')[20:560]; X=cv2.addWeighted(X,1.3,cv2.GaussianBlur(X,(0,0),1.6),-.3,0)
w=cv2.resize(X,(2112,1188),interpolation=cv2.INTER_CUBIC); cv2.imwrite('wide.png',w)
t=cv2.resize(X,(1280,720),interpolation=cv2.INTER_AREA); s=380; o=np.zeros_like(t); o[:,s:]=t[:,:1280-s]
B=cv2.GaussianBlur(cv2.resize(t[:,:400],(s,720)),(0,0),14); o[:,:s]=cv2.convertScaleAbs(B,alpha=.6)
f=60; a=np.linspace(0,1,f)[None,:,None]; o[:,s:s+f]=(t[:,:f]*a+o[:,s:s+f]*(1-a)).astype(np.uint8)*0+(t[:,:f]*a+cv2.convertScaleAbs(B[:,-1:].repeat(f,1),alpha=.6)*(1-a)).astype(np.uint8)
cv2.imwrite('thumb_bg.png',o); cv2.imwrite('/home/claude/w.jpg',cv2.resize(w,(1280,720),interpolation=cv2.INTER_AREA))
