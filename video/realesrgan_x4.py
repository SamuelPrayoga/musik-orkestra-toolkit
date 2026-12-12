import torch,torch.nn as nn,torch.nn.functional as F,cv2,numpy as np,sys,time
class RDB(nn.Module):
    def __init__(s,nf=64,gc=32):
        super().__init__()
        s.conv1=nn.Conv2d(nf,gc,3,1,1);s.conv2=nn.Conv2d(nf+gc,gc,3,1,1);s.conv3=nn.Conv2d(nf+2*gc,gc,3,1,1);s.conv4=nn.Conv2d(nf+3*gc,gc,3,1,1);s.conv5=nn.Conv2d(nf+4*gc,nf,3,1,1);s.l=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        x1=s.l(s.conv1(x));x2=s.l(s.conv2(torch.cat((x,x1),1)));x3=s.l(s.conv3(torch.cat((x,x1,x2),1)));x4=s.l(s.conv4(torch.cat((x,x1,x2,x3),1)));x5=s.conv5(torch.cat((x,x1,x2,x3,x4),1))
        return x5*0.2+x
class RRDB(nn.Module):
    def __init__(s,nf=64):
        super().__init__(); s.rdb1=RDB(nf);s.rdb2=RDB(nf);s.rdb3=RDB(nf)
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*0.2+x
class Net(nn.Module):
    def __init__(s,nf=64,nb=23):
        super().__init__()
        s.conv_first=nn.Conv2d(3,nf,3,1,1);s.body=nn.Sequential(*[RRDB(nf) for _ in range(nb)]);s.conv_body=nn.Conv2d(nf,nf,3,1,1)
        s.conv_up1=nn.Conv2d(nf,nf,3,1,1);s.conv_up2=nn.Conv2d(nf,nf,3,1,1);s.conv_hr=nn.Conv2d(nf,nf,3,1,1);s.conv_last=nn.Conv2d(nf,3,3,1,1);s.l=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        f=s.conv_first(x); f=f+s.conv_body(s.body(f))
        f=s.l(s.conv_up1(F.interpolate(f,scale_factor=2,mode='nearest')));f=s.l(s.conv_up2(F.interpolate(f,scale_factor=2,mode='nearest')))
        return s.conv_last(s.l(s.conv_hr(f)))
torch.set_num_threads(2)
m=Net(); sd=torch.load('/root/work/models/RealESRGAN_x4plus.pth',map_location='cpu'); m.load_state_dict(sd.get('params_ema',sd)); m.eval()
def up(src,dst,tile=200,pad=10):
    img=cv2.imread(src)[:,:,::-1].astype(np.float32)/255; h,w=img.shape[:2]; out=np.zeros((h*4,w*4,3),np.float32)
    for y in range(0,h,tile):
        for x in range(0,w,tile):
            ya,xa=max(y-pad,0),max(x-pad,0); yb,xb=min(y+tile+pad,h),min(x+tile+pad,w)
            t=torch.from_numpy(img[ya:yb,xa:xb].transpose(2,0,1).copy())[None]
            with torch.no_grad(): o=m(t)[0].numpy().transpose(1,2,0)
            yy,xx=min(y+tile,h),min(x+tile,w)
            out[y*4:yy*4,x*4:xx*4]=o[(y-ya)*4:(y-ya+yy-y)*4,(x-xa)*4:(x-xa+xx-x)*4]
    cv2.imwrite(dst,(np.clip(out,0,1)[:,:,::-1]*255).round().astype(np.uint8))
t=time.time(); up(sys.argv[1],sys.argv[2]); print('ok',time.time()-t)
