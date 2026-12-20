# Foto 4:3 -> 16:9: gereja tidak diubah; sisi kanan (langit, pohon, gapura) dilebarkan tipis dan merata.
import cv2, numpy as np
X=cv2.imread('src.png'); h,w=X.shape[:2]; S=w/2212; print(w,h)
def wide(y0,y1,OH):
    need=(y1-y0)*16/9-2212; s=np.ones(2212); c=np.zeros(2212)
    t=np.clip((np.arange(2212)-1100)/260,0,1); c=t*t*(3-2*t)                # rata sampai tepi kanan supaya kabel tetap lurus
    s+=c*need/c.sum(); cx=np.concatenate([[0],np.cumsum(s)]); OW=OH*16//9
    u=np.interp((np.arange(OW)+.5)/OW*cx[-1],cx,np.arange(2213)); v=y0+(np.arange(OH)+.5)/OH*(y1-y0); print('regang maks',round(s.max(),2))
    mx=np.repeat((u*S-.5)[None],OH,0).astype(np.float32); my=np.repeat((v*S-.5)[:,None],OW,1).astype(np.float32)
    return cv2.remap(X,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
W=wide(140,1480,1188); cv2.imwrite('wide.png',W); cv2.imwrite('thumb_bg.png',cv2.resize(W,(1280,720),interpolation=cv2.INTER_AREA)); cv2.imwrite('lihat.jpg',cv2.resize(W,(1280,720),interpolation=cv2.INTER_AREA))
