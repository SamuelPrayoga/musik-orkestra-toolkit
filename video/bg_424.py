# Foto 4:3 -> 16:9 tanpa memotong gereja: bagian tengah (gereja) tetap proporsional, hanya tepi (langit, bangsal, pohon) yang dilebarkan halus.
import cv2, numpy as np, sys, os
im=cv2.imread('src.png'); h0,w0=im.shape[:2]; print(w0,h0)
X=im; S=X.shape[1]/1600
def wide(y0,y1,cl,cr,left,OH):
    """cl..cr = kolom yang tidak diubah; left = bagian tambahan lebar di sisi kiri (0..1)"""
    H=y1-y0; need=H*16/9-1600; eL,eR=need*left,need*(1-left)
    s=np.ones(1600)
    for e,rng in((eL,np.arange(cl)[::-1]),(eR,np.arange(cr,1600))):
        n=len(rng); r=np.arange(n)/n; w=np.minimum(1,r/.45); w=w*w*(3-2*w); s[rng]+=w*e/w.sum()
    cx=np.concatenate([[0],np.cumsum(s)]); OW=OH*16//9
    u=np.interp((np.arange(OW)+.5)/OW*cx[-1],cx,np.arange(1601))
    v=y0+(np.arange(OH)+.5)/OH*H
    mx=np.repeat(((u)*S-.5)[None],OH,0).astype(np.float32); my=np.repeat((v*S-.5)[:,None],OW,1).astype(np.float32)
    print('regang maks',round(s.max(),2)); return cv2.remap(X,mx,my,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
cv2.imwrite('wide.png',wide(20,1140,500,1400,.6,1188)); cv2.imwrite('thumb_bg.png',wide(20,1140,490,1400,1.0,720))
a=cv2.resize(cv2.imread('wide.png'),(960,540)); b=cv2.resize(cv2.imread('thumb_bg.png'),(960,540)); cv2.imwrite('lihat.png',np.vstack([a,b]))
