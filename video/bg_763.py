# Foto potret kecil (436x704, EDSR x2) -> 16:9.  Bangunan tidak diubah sama sekali; hanya langit yang diteruskan ke kiri/kanan (pantulan langit saja, kabur bertahap).
import cv2, numpy as np
X=cv2.imread('x2.png'); X=cv2.addWeighted(X,1.3,cv2.GaussianBlur(X,(0,0),1.6),-.3,0); H,W=X.shape[:2]; S=W/436
g=cv2.cvtColor(X,cv2.COLOR_BGR2GRAY); N=int(104*S)
def sky(side):                                   # strip langit 104 px dari tepi; bagian atap diganti warna langit tepat di atasnya
    P=(X[:,:N] if side<0 else X[:,::-1][:,:N]).copy(); G=(g[:,:N] if side<0 else g[:,::-1][:,:N])
    r=np.array([int(np.argmax(G[:,i]<110)) or H for i in range(N)]); r=np.minimum(r,np.median(np.lib.stride_tricks.sliding_window_view(np.pad(r,7,mode='edge'),15),1)).astype(int)
    for i in range(N): y=max(8,r[i]-12); P[y:,i]=P[y-8:y,i].mean(0)
    return cv2.GaussianBlur(P,(0,0),3)
y0,y1,OH,OW=6,449,1188,2112; k=OH/(y1-y0); M=lambda I: cv2.resize(I[int(y0*S):int(y1*S)],(int(round(I.shape[1]/S*k)),OH),interpolation=cv2.INTER_CUBIC)
C=M(X); cw=C.shape[1]; x0=OW//2-int(216*k); out=np.zeros((OH,OW,3),np.uint8); out[:,x0:x0+cw]=C
L=M(sky(-1)); R=M(sky(1)); n=L.shape[1]; tri=lambda d: np.where((d//n)%2==0,d%n,n-1-d%n)
out[:,:x0]=L[:,tri(np.arange(x0)[::-1])]; out[:,x0+cw:]=R[:,tri(np.arange(OW-x0-cw))]
xx=np.arange(OW); d=np.maximum(x0-xx,xx-(x0+cw-1)).astype(np.float32)
for s,t0,w in((10,0,60),(34,70,200)): B=cv2.GaussianBlur(out,(0,0),s); m=np.clip((d-t0)/w,0,1)[None,:,None]; out=(out*(1-m)+B*m).astype(np.uint8)
cv2.imwrite('wide.png',out)
# thumbnail: gereja utuh di kanan, kiri = langit gelap
ph=cv2.resize(X,(int(round(436*720/704)),720),interpolation=cv2.INTER_AREA); pw=ph.shape[1]; T=np.zeros((720,1280,3),np.uint8); T[:,1280-pw:]=ph
sk=cv2.resize(cv2.GaussianBlur(sky(-1),(0,0),30)[:int(400*S)],(1280-pw+120,720)); a=T.astype(np.float32); e=1280-pw; a[:,:e]=sk[:,:e]; cv2.imwrite('thumb_bg.png',a.astype(np.uint8)); print(e)
cv2.imwrite('lihat.jpg',np.vstack([cv2.resize(out,(1280,720),interpolation=cv2.INTER_AREA),cv2.imread('thumb_bg.png')]))
