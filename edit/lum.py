"""Small brightness maps of every rendered frame, and the calm level each spot sits at over half a second. usage: lum.py <frames dir>. Writes lum.npz there for cut.py."""
import numpy as np,sys
from PIL import Image
from concurrent.futures import ThreadPoolExecutor
R=dict(b=(0,96),c=(5,146),d=(0,107),e=(0,113),f=(0,254),g=(2,204)); W,H=96,54; O={}
def one(a):
    im=Image.open(f"{sys.argv[1]}/{a[0]}/{a[1]:05d}.jpg"); im.draft("RGB",(320,180)); v=np.asarray(im.convert("RGB"),np.float32)/255; v=np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722],np.float32); return np.asarray(Image.fromarray(v.astype(np.float32)).resize((W,H),Image.BOX))
def blur(q,k):
    k=np.array(k,np.float32)/sum(k); n=len(k)//2
    for ax in(1,2): p=[(0,0)]*3; p[ax]=(n,n); z=np.pad(q,p,"edge"); q=sum(k[i]*np.take(z,range(i,i+q.shape[ax]),ax) for i in range(len(k)))
    return q
with ThreadPoolExecutor(8) as ex:
    for s,(a,b) in R.items():
        L=blur(np.stack(list(ex.map(one,[(s,f) for f in range(a,b+1)]))),[1,3,4,3,1]); n=7; z=np.pad(L,((n,n),(0,0),(0,0)),"reflect"); T=np.stack([np.percentile(z[i:i+2*n+1],30 if s in "ef" else 45,axis=0) for i in range(len(L))]); t=np.pad(T,((2,2),(0,0),(0,0)),"edge"); T=(t[:-4]+t[1:-3]+t[2:-2]+t[3:-1]+t[4:])/5; O[s+"L"]=L; O[s+"T"]=T
np.savez(sys.argv[1]+"/lum.npz",**{k:v.astype(np.float32) for k,v in O.items()})
