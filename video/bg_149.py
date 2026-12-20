# Foto potret kecil (452x678, EDSR x2), langit aslinya putih polos -> 16:9.  Bangunan tidak diubah; hanya langit putih yang diganti gradasi biru senja lembut.
import cv2, numpy as np
X=cv2.imread('x2.png'); H,W=X.shape[:2]; S=W/452; g=X.min(2)
bw=((g>=244)*255).astype(np.uint8); bw=cv2.morphologyEx(bw,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); ff=np.zeros((H+2,W+2),np.uint8); t=bw.copy()
for sx,sy in((2,2),(W-3,2),(2,int(380*S)),(W-3,int(300*S))):
    if t[sy,sx]==255: cv2.floodFill(t,ff,(sx,sy),128)
sky=(t==128).astype(np.uint8)
for _ in range(2):                                                  # serpihan putih kecil yang menempel di tepi atap ikut jadi langit
    near=cv2.dilate(sky,np.ones((13,13),np.uint8)); n,lb,st,_c=cv2.connectedComponentsWithStats(((g>=185)&(sky==0)).astype(np.uint8),connectivity=4)
    for i in range(1,n):
        if st[i,4]<170 and near[lb==i].any() and st[i,1]<int(440*S): sky[lb==i]=1
u0,u1=int(62*S),int(150*S); sky[u0:u1][g[u0:u1]>=165]=1                # puncak menara tidak punya bagian putih: semua sisa putih = langit
def grad(h,w):
    y=np.linspace(0,1,h); c=np.array([[118,74,44],[168,122,86],[206,178,158],[222,206,200]],np.float32); p=[0,.42,.85,1.2]
    return np.stack([np.interp(y,p,c[:,i]) for i in range(3)],1)[:,None,:].repeat(w,1).astype(np.float32)
Xs=cv2.addWeighted(X,1.25,cv2.GaussianBlur(X,(0,0),1.5),-.25,0).astype(np.float32)
b=cv2.GaussianBlur(cv2.dilate(sky,np.ones((3,3),np.uint8)).astype(np.float32),(0,0),.9)[:,:,None]
def make(OW,OH,y0,y1,cx):                                           # potong baris y0..y1 foto, gereja berpusat di cx
    k=OH/(y1-y0); cw=int(round(452*k)); a0,a1=int(y0*S),int(y1*S); G=grad(a1-a0,W); f=Xs[a0:a1]; P=f*(1-b[a0:a1])+f*G/255*b[a0:a1]
    j0,j1,i0,i1=0,max(1,int(59*S)-a0),int(322*S),int(362*S)          # salib: abu tipis di atas putih -> terang di atas langit
    a=np.clip((250-g[a0:a0+j1,i0:i1].astype(np.float32))/80,0,1)[:,:,None]; P[j0:j1,i0:i1]=G[j0:j1,i0:i1]*(1-a)+238*a
    P=cv2.resize(P,(cw,OH),interpolation=cv2.INTER_CUBIC if cw>W else cv2.INTER_AREA); out=grad(OH,OW); x0=int(cx-200*k); u,v=max(0,x0),min(OW,x0+cw); out[:,u:v]=P[:,u-x0:v-x0]
    out+=np.random.default_rng(1).normal(0,1.3,(OH,OW,1)); return np.clip(out,0,255).astype(np.uint8)
w=make(2112,1188,4,446,1056); cv2.imwrite('wide.png',w); th=make(1280,720,4,604,1015); cv2.imwrite('thumb_bg.png',th)
cv2.imwrite('/home/claude/z.jpg',np.hstack([w[0:800,1150:1800],w[380:1180,400:1000]])) 
