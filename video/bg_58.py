# Foto potret 960x1280 -> 16:9: baris 10..736 (salib sampai jendela bawah; orang di depan pintu tidak ikut), sisi kiri-kanan (pohon dan langit) dilebarkan halus.  Gereja tidak diubah.
import cv2, numpy as np
a=cv2.imread('src.png'); Y0,Y1=10,736; a=a[Y0:Y1]; h=Y1-Y0; p=int(np.ceil((h*16/9-960)/2)); print('pad',p)

def side(n,out):                                                    # lebarkan n kolom tepi (hanya pohon dan langit) jadi out kolom; laju 1 di sisi dalam, mulus ke luar
    d=np.arange(out+1); r=np.interp(d,[0,60,out],[1,.5,.5]); f=np.concatenate([[0],np.cumsum((r[1:]+r[:-1])/2)]); return f*(n/f[-1])
L,R=165,200; fl=side(L,L+p); fr=side(R,R+p); X=np.concatenate([(L-fl)[::-1][:-1],np.arange(L,960-R),(960-R)+fr[:-1]]).astype(np.float32)
b=cv2.remap(a,np.repeat(X[None],h,0),np.repeat(np.arange(h,dtype=np.float32)[:,None],len(X),1),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); w=cv2.resize(b,(2112,1188),interpolation=cv2.INTER_LANCZOS4); w=cv2.addWeighted(w,1.35,cv2.GaussianBlur(w,(0,0),2),-.35,0); cv2.imwrite('wide.png',w)
k=720/h; c=cv2.resize(b,(int(b.shape[1]*k),720),interpolation=cv2.INTER_AREA); cx=int((445+p)*k); x0=1003-cx; o=np.zeros((720,1280,3),np.uint8); s0=max(0,-x0); n=min(1280-max(0,x0),c.shape[1]-s0); o[:,max(0,x0):max(0,x0)+n]=c[:,s0:s0+n]; cv2.imwrite('thumb_bg.png',o)
cv2.imwrite('/home/claude/w.jpg',cv2.resize(w,(1280,720),interpolation=cv2.INTER_AREA))
