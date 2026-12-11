# remove the semi-opaque grey "www.hkbp.or.id" text from the church photo (user has the owner's permission)
import cv2,numpy as np,sys
src,dst=sys.argv[1],sys.argv[2]
im=cv2.imread(src); f=im.astype(np.float32)
x0,x1,y0,y1=425,862,462,524
box=f[y0:y1,x0:x1]
mx=box.max(2); mn=box.min(2); sat=mx-mn; lum=box.mean(2)
bg=cv2.medianBlur(im[y0:y1,x0:x1],31).astype(np.float32); bsat=bg.max(2)-bg.min(2); blum=bg.mean(2)
grey=(sat<28)&(lum>150)&(lum<228)&(bsat>45)                       # grey glyph over a coloured background
diff=(np.abs(lum-blum)>14)&(sat<40)&(np.abs(sat-bsat)>25)
m=(grey|diff).astype(np.uint8)
n,lab,st,_=cv2.connectedComponentsWithStats(m)
keep=np.zeros_like(m)
for i in range(1,n):
    if st[i,cv2.CC_STAT_AREA]>=4 and st[i,cv2.CC_STAT_HEIGHT]<=50: keep[lab==i]=1
keep=cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
mask=np.zeros(im.shape[:2],np.uint8); mask[y0:y1,x0:x1]=cv2.dilate(keep,np.ones((3,3),np.uint8),iterations=2)
out=np.zeros_like(im)
cv2.xphoto.inpaint(im,1-mask,out,cv2.xphoto.INPAINT_FSR_FAST)
cv2.imwrite(dst,out); cv2.imwrite('mask.png',mask*255)
c=np.vstack([im[440:545,400:880],out[440:545,400:880],cv2.cvtColor(mask[440:545,400:880]*255,cv2.COLOR_GRAY2BGR)])
cv2.imwrite('wmchk.png',cv2.resize(c,None,fx=2,fy=2)); print(mask.sum())
