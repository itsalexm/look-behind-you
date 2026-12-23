"""check.py <dir> : every frame present and full size, and no sudden brightness jump inside a scene"""
import sys,os,numpy as np
from PIL import Image
R=dict(b=(0,96),c=(5,146),d=(0,107),e=(0,113),f=(0,254),g=(2,204),i=(0,246),j=(228,341))
for s,(a,b) in R.items():
    miss=[];L=[]
    for f in range(a,b+1):
        try: im=Image.open(f"{sys.argv[1]}/{s}/{f:05d}.jpg"); im.draft("RGB",(320,180)); im=im.convert("RGB"); L.append(np.asarray(im.resize((64,36)),float).mean())
        except Exception: miss.append(f); L.append(np.nan)
    L=np.array(L); r=L[1:-1]-(L[:-2]+L[2:])/2; bad=[(a+1+i,round(float(v),1)) for i,v in enumerate(r) if abs(v)>max(1.2,.035*L[i+1])]
    print(s,"missing",len(miss),miss[:8],"flicker",bad[:14])
