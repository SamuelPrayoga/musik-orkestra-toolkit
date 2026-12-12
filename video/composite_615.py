import cv2,numpy as np,sys
PW,X,Y=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
bg=cv2.imread('church_x4_raw.png').astype(np.float32)
pl=cv2.imread('plane_x4.png').astype(np.float32)
al=cv2.imread('plane_cut.png',cv2.IMREAD_UNCHANGED)[...,3]
al=cv2.resize(al,(pl.shape[1],pl.shape[0]),interpolation=cv2.INTER_CUBIC).astype(np.float32)/255
al=cv2.erode(al,np.ones((5,5),np.uint8)); al=cv2.GaussianBlur(al,(0,0),1.2)
ys,xs=np.nonzero(al>0.5); y0,y1,x0,x1=ys.min(),ys.max(),xs.min(),xs.max()
pl=pl[y0-8:y1+8,x0-8:x1+8]; al=al[y0-8:y1+8,x0-8:x1+8]
s=PW/pl.shape[1]; pl=cv2.resize(pl,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); al=cv2.resize(al,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
h,w=al.shape; sky=bg[Y:Y+h,X:X+w].copy(); skyc=np.median(sky.reshape(-1,3),0)
pl=pl*0.88+skyc*0.12                                         # a little further away: a touch more atmosphere
a=al[...,None]; bg[Y:Y+h,X:X+w]=sky*(1-a)+pl*a
out=bg.astype(np.uint8); cv2.imwrite('church_x4.png',out)
cv2.imwrite('/mnt/user-data/outputs/HKBP Sipintupintu - Latar HD.jpg',out,[cv2.IMWRITE_JPEG_QUALITY,95])
cv2.imwrite('/home/claude/final_small.jpg',cv2.resize(out,(1478,830),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,88])
