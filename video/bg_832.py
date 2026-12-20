# Foto potret -> 16:9: gereja tetap proporsional di tengah; sisi kiri/kanan (langit, kota, pohon) dilebarkan halus lalu diteruskan sebagai pantulan yang makin kabur.
import cv2, numpy as np
X=cv2.imread('src.png'); h,w=X.shape[:2]; S=w/1080; print(w,h)
def wide(y0,y1,OH,OW,cx_):
    """cx_ = posisi tengah gereja (0..1) di kanvas"""
    k=(y1-y0)/OH; mid=537.; px=(np.arange(OW)+.5-OW*cx_)*k                     # jarak dari tengah gereja dalam piksel foto
    c=330.; a=np.abs(px); extra=np.clip(a-c,0,None); src=np.where(a<=c,a,c+extra/(1+.45*np.clip(extra/160,0,1)))   # di luar c: regang sampai 1.45x
    u=mid+np.sign(px)*src; out=np.maximum(-u,u-1079)                            # >0 = di luar foto (dipantulkan)
    u=np.where(u<0,-u,u); u=np.where(u>1079,2158-u,u); v=y0+(np.arange(OH)+.5)*k
    I=cv2.remap(X,np.repeat((u*S)[None],OH,0).astype(np.float32),np.repeat((v*S-.5)[:,None],OW,1).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    print('di luar foto maks',round(out.max()))
    for s,t0 in((6,-60),(16,10),(34,90)):                                       # kabur bertahap ke arah luar
        B=cv2.GaussianBlur(I,(0,0),s*OH/1188); m=np.clip((out-t0)/90,0,1)[None,:,None].astype(np.float32); I=(I*(1-m)+B*m).astype(np.uint8)
    return I
cv2.imwrite('wide.png',wide(85,1085,1188,2112,.5)); cv2.imwrite('thumb_bg.png',wide(85,1085,720,1280,.71))
cv2.imwrite('lihat.jpg',np.vstack([cv2.resize(cv2.imread('wide.png'),(1280,720),interpolation=cv2.INTER_AREA),cv2.imread('thumb_bg.png')]))
