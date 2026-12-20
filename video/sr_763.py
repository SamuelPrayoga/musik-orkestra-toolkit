import cv2,time
im=cv2.imread('src.png'); print(im.shape); sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('../video/edsr/models/EDSR_x2.pb'); sr.setModel('edsr',2); t=time.time()
import numpy as np
h,w=im.shape[:2]; o=np.zeros((h*2,w*2,3),np.uint8); B=176; P=12
for y in range(0,h,B):
    for x in range(0,w,B):
        y0,x0=max(0,y-P),max(0,x-P); u=sr.upsample(im[y0:min(h,y+B+P),x0:min(w,x+B+P)]); a,b=min(B,h-y),min(B,w-x); o[y*2:(y+a)*2,x*2:(x+b)*2]=u[(y-y0)*2:(y-y0+a)*2,(x-x0)*2:(x-x0+b)*2]
cv2.imwrite('x2.png',o); print('ok',round(time.time()-t))
