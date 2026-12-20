# Foto potret kecil (466x658, EDSR x2) -> 16:9: foto utuh di tengah (tidak diregangkan), sisi kiri-kanan diisi salinan foto yang sama diperbesar, diburamkan, dan digelapkan.
import cv2, numpy as np
X=cv2.imread('x2.png'); X=cv2.addWeighted(X,1.3,cv2.GaussianBlur(X,(0,0),1.6),-.3,0); h,w=X.shape[:2]
def make(OW,OH,cx,y0=0,y1=None):
    y1=y1 or h; P=X[y0:y1]; k=OH/(y1-y0); P=cv2.resize(P,(int(w*k),OH),interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_CUBIC); pw=P.shape[1]
    s=max(OW/w,OH/h)*1.08; B=cv2.resize(cv2.resize(X,(w//4,h//4),interpolation=cv2.INTER_AREA),(int(w*s),int(h*s)),interpolation=cv2.INTER_LINEAR)
    B=cv2.GaussianBlur(B,(0,0),18); bx,by=(B.shape[1]-OW)//2,(B.shape[0]-OH)//2; out=cv2.convertScaleAbs(B[by:by+OH,bx:bx+OW],alpha=.62)
    x0=int(cx-pw/2); m=np.ones((OH,pw),np.float32); f=max(8,pw//5); r=np.linspace(0,1,f); m[:,:f]*=r; m[:,-f:]*=r[::-1]; m=m[:,:,None]
    a,b=max(0,x0),min(OW,x0+pw); reg=out[:,a:b].astype(np.float32); out[:,a:b]=(P[:,a-x0:b-x0]*m[:,a-x0:b-x0]+reg*(1-m[:,a-x0:b-x0])).astype(np.uint8); return out
w1=make(2112,1188,1056,0,1240); cv2.imwrite('wide.png',w1); cv2.imwrite('thumb_bg.png',make(1280,720,1010,0,1240)); cv2.imwrite('/home/claude/w.jpg',cv2.resize(w1,(1280,720),interpolation=cv2.INTER_AREA))
