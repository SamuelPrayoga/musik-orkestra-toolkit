# Channel trailer medley: six arrangements, phrase-aligned excerpts, 1.5 s equal-power crossfades, -14 LUFS.
import subprocess, numpy as np, soundfile as sf, pyloudnorm as pl, json
O='/mnt/user-data/outputs/'
SEG=[('Buku Ende HKBP No. 192 - O Tuhan Jesus Raja | BL 60.mp3',5.0,24.5,'192','60','O Tuhan Jesus Raja','../video192/church_x4.png'),
('Buku Ende HKBP No. 51 - Tole, Puji ma Tuhanta | BL 31.mp3',117.9,135.6,'51','31','Tole, Puji ma Tuhanta','../video051/church_x4.png'),
('Buku Ende HKBP No. 52 - Hatuaon do | BL 55.mp3',207.5,228.0,'52','55','Hatuaon do','../video052/church_x4.png'),
('Buku Ende HKBP No. 62 - Halalas ni Roha Godang | BL 172.mp3',129.8,150.5,'62','172','Halalas ni Roha Godang','../video062/church_x4.png'),
('Buku Ende HKBP No. 605 - Las ma Roham | BL 605.mp3',71.9,95.4,'605','605','Las ma Roham','../video605/church_x4.png'),
('Buku Ende HKBP No. 610 - Pasangap ma | BL 610.mp3',137.6,173.8,'610','610','Pasangap ma','../video610/church_x4.png')]
SR=48000; XF=1.5; out=np.zeros((0,2),np.float32); starts=[]
for i,(f,a,b,*_) in enumerate(SEG):
    raw=subprocess.run(['ffmpeg','-v','error','-ss',str(a),'-t',str(b-a),'-i',O+f,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    x=np.frombuffer(raw,np.float32).reshape(-1,2).copy(); n=int(XF*SR); t=np.linspace(0,1,n)[:,None]
    if i>0: x[:n]*=np.sin(t*np.pi/2)
    if i<len(SEG)-1: x[-n:]*=np.cos(t*np.pi/2)
    else: x[-int(3*SR):]*=np.linspace(1,0,int(3*SR))[:,None]**1.5
    st=0 if i==0 else len(out)-n; starts.append(st/SR)
    y=np.zeros((max(len(out),st+len(x)),2),np.float32); y[:len(out)]=out; y[st:st+len(x)]+=x; out=y
L=pl.Meter(SR).integrated_loudness(out); out*=10**((-14-L)/20); pk=np.abs(out).max()
if pk>0.89: out*=0.89/pk
pad=np.zeros((int(0.5*SR),2),np.float32); out=np.vstack([pad,out,pad])
sf.write('medley.wav',out,SR,subtype='FLOAT')
json.dump({'seg':[dict(file=s[0],be=s[3],bl=s[4],title=s[5],photo=s[6],t0=st+0.5,dur=s[2]-s[1]) for s,st in zip(SEG,starts)],'total':len(out)/SR},open('timeline.json','w'),indent=1)
print(round(len(out)/SR,1),[round(s+0.5,1) for s in starts],round(pl.Meter(SR).integrated_loudness(out),1))
