"""mask.py CLIP T0 T1 OUT.npz 'POINTS' : the outline of the hoodie in each frame of a clip, with SAM 2.1 (Apache-2.0, free for commercial work).
WORK = folder with the 720 px wide copies p_264.mp4 ... and SAM = folder with the files of huggingface.co/facebook/sam2.1-hiera-small
POINTS = python dict {time: ([(x,y) on the hoodie], [(x,y) not on it])}, 0 to 1, followed in a straight line between the times"""
import sys,cv2,numpy as np,torch,os
from transformers import Sam2Model
c,t0,t1,out,pts=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4],eval(sys.argv[5]); torch.set_num_threads(int(os.environ.get('TH','2')))
m=Sam2Model.from_pretrained(os.environ['SAM']).eval(); mean,std=np.array([.485,.456,.406]),np.array([.229,.224,.225]); v=cv2.VideoCapture(f'{os.environ['WORK']}/p_{c}.mp4'); M={}; T=[]; i=0; ks=sorted(pts)
A=np.array([[*pts[k][0],*pts[k][1]] for k in ks],float); npos=len(pts[ks[0]][0])
while True:
    ok,f=v.read()
    if not ok or i>t1*30+.5: break
    if i>=t0*30-.5:
        H,Wd=f.shape[:2]; p=np.stack([[np.interp(i/30,ks,A[:,j,d]) for d in (0,1)] for j in range(A.shape[1])])*[Wd,H]
        x=(cv2.resize(f,(1024,1024),interpolation=cv2.INTER_AREA)[...,::-1]/255.-mean)/std
        with torch.no_grad(): o=m(pixel_values=torch.tensor(x.transpose(2,0,1)[None],dtype=torch.float32),input_points=torch.tensor((p/[Wd,H]*1024)[None,None],dtype=torch.float32),input_labels=torch.tensor([[[1]*npos+[0]*(len(p)-npos)]]),multimask_output=False)
        z=cv2.resize(o.pred_masks.float().reshape(256,256).numpy(),(Wd,H),interpolation=cv2.INTER_CUBIC); z=(z>0).astype(np.uint8)
        k,lab,st,_=cv2.connectedComponentsWithStats(z); z=(lab==max(range(1,k),key=lambda j:st[j,4])).astype(np.uint8) if k>1 else z; z=cv2.morphologyEx(z,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); M[str(i)]=z*255
        if len(M)%6==1: g=cv2.cvtColor(cv2.cvtColor(f,6),8); a=cv2.GaussianBlur(z*255,(0,0),1.5)[...,None]/255.; h=(g*(1-a)+f*a).astype(np.uint8); [cv2.circle(h,tuple(map(int,x)),8,(0,255,0) if n<npos else (0,0,255),-1) for n,x in enumerate(p)]; T.append(cv2.resize(h,(360,640),interpolation=3))
    i+=1
np.savez_compressed(out,**M); cv2.imwrite(out[:-4]+'.png',np.hstack(T)); print(out,len(M))
