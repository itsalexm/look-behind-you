"""flash.py <video> : where the picture flashes. Counts jumps in relative luminance of 0.1 or more (the photosensitivity threshold) and how much of the frame they cover."""
import sys,subprocess,numpy as np
W,H=64,36
def lum(f):
    v=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",f,"-vf",f"scale={W}:{H}:flags=area,format=rgb24","-f","rawvideo","-"],capture_output=True).stdout,np.uint8).reshape(-1,H*W,3)/255.; return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)@[.2126,.7152,.0722]
L=lum(sys.argv[1]); n=len(L); area=np.zeros(n)
# a flash at a pixel: it rises by 0.1 and falls by 0.1 again (or the reverse) inside 8 frames
for i in range(n):
    a,b=max(0,i-4),min(n,i+5); up=np.minimum(L[i]-L[a:i+1].min(0),L[i]-L[i:b].min(0)); dn=np.minimum(L[a:i+1].max(0)-L[i],L[i:b].max(0)-L[i]); area[i]=(np.maximum(up,dn)>=.1).mean()
m=L.mean(1); print("brightest frame %.2f at %.2fs"%(m.max(),m.argmax()/24),"| largest one-frame rise %.2f at %.2fs"%(np.diff(m).max(),(np.diff(m).argmax()+1)/24))
hot=[i for i in range(n) if area[i]>=.10]; g=[]
for i in hot:
    if g and i-g[-1][1]<=6: g[-1][1]=i
    else: g.append([i,i])
print("frames with a flash over 10%% of the picture: %d, over 25%%: %d"%(len(hot),(area>=.25).sum())); print("  ".join("%.1f-%.1fs(%d%%)"%(a/24,b/24,100*area[a:b+1].max()) for a,b in g))

# same count on a coarse grid: real flicker of a whole region, not small things moving past
C=L.reshape(n,H//4,4,W//4,4).mean((2,4)).reshape(n,-1); q=np.zeros(n)
for i in range(n):
    a,b=max(0,i-4),min(n,i+5); up=np.minimum(C[i]-C[a:i+1].min(0),C[i]-C[i:b].min(0)); dn=np.minimum(C[a:i+1].max(0)-C[i],C[i:b].max(0)-C[i]); q[i]=(np.maximum(up,dn)>=.1).mean()
g=[]
for i in [i for i in range(n) if q[i]>=.10]:
    if g and i-g[-1][1]<=6: g[-1][1]=i
    else: g.append([i,i])
print("REGION flicker frames over 10%%: %d, over 25%%: %d"%((q>=.1).sum(),(q>=.25).sum())," ".join("%.1f-%.1fs(%d%%)"%(a/24,b/24,100*q[a:b+1].max()) for a,b in g))
