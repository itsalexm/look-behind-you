"""cut.py <frames dir> <height> <out.mp4> [step] : lays every scene on one timeline at 24 fps, joins them, writes the picture only."""
import sys,os,subprocess,numpy as np
from PIL import Image
D,HH,OUT=sys.argv[1],int(sys.argv[2]),sys.argv[3]; ST=int(sys.argv[4]) if len(sys.argv)>4 else 1; WW=HH*16//9
R=dict(b=(0,96),c=(5,146),d=(0,107),e=(0,113),f=(0,254),g=(2,204),i=(0,246),j=(228,341)); APP=len([f for f in os.listdir(f"{D}/app")if f.endswith("png")]) if os.path.isdir(f"{D}/app") else 86
cache={}
def get(s,f):
    if s in("app","look"): p=f"{D}/{s}/{max(0,min(f,10**6)):05d}.png"; k=(p,)
    else:
        a,b=R[s]; f=int(np.clip(f,a,b)); f=min(f,b); g=a+(f-a)//ST*ST; p=f"{D}/{s}/{g:05d}.jpg"
        while not os.path.exists(p) and g>a: g-=1; p=f"{D}/{s}/{g:05d}.jpg"
    if p in cache: return cache[p]
    im=Image.open(p)
    if p.endswith("jpg") and HH<=720: im.draft("RGB",(WW,HH))
    im=np.asarray(im.convert("RGB").resize((WW,HH),Image.LANCZOS),np.float32)/255
    if s in SOFT: im=soften(im,s,g)
    cache[p]=im
    if len(cache)>int(os.environ.get('CACHE','60')): cache.pop(next(iter(cache)))
    return im
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
def mix(a,b,k): return srgb(lin(a)*(1-k)+lin(b)*k)
ss=lambda x:x*x*(3-2*x)
from PIL import ImageFilter
# large bright areas are held down (small bright things, like words and light lines, keep their glow): brightness where it starts, how much of the rest is kept, tint of what is held down
CLAY=(1.,.80,.68)
SOFT=dict(b=(.17,.2,CLAY),c=(.26,.2,(.95,1.,1.)),d=(.34,.25,(1,1,1)),e=(.2,.15,CLAY),f=(.40,.12,CLAY),g=(.5,.4,(1,1,1)))
CALM=dict(b=(.03,.2),c=(.02,.12),d=(.025,.15),e=(.015,.10),f=(.012,.08),g=(.035,.22))  # how far above its usual level a spot may jump, and how much of the rest is kept
LUM=np.load(f"{D}/lum.npz"); R0=dict(b=0,c=5,d=0,e=0,f=0,g=2)
def soften(im,s,f):
    """1. a spot that is brighter than it usually is within half a second (a ring rushing past, a pulse) is pulled back towards its usual level. 2. big steady glare is capped. Words and light lines that stay put are left alone."""
    knee,keep,tint=SOFT[s]; A=LUM[s+"L"][f-R0[s]]; T_=LUM[s+"T"][f-R0[s]]; m,k=CALM[s]; B=np.minimum(A,T_+m+np.maximum(A-T_-m,0)*k); C=np.where(B>knee,knee+(B-knee)*keep,B); up=lambda q:np.asarray(Image.fromarray(q.astype(np.float32)).resize((WW,HH),Image.BICUBIC)); g=np.clip(up(C/np.maximum(A,1e-4)),0,1); Au=np.maximum(up(A),1e-4)
    L=lin(im); Y=L@np.array([.2126,.7152,.0722],np.float32); w=np.clip(Y/Au*1.6-.3,0,1); w=w*w*(3-2*w); g=1-(1-g)*w; h=(1-g)[...,None]*.7; return srgb(L*g[...,None]*(1-h+h*np.array(tint,np.float32))).astype(np.float32)
# clips: (scene, first, last, frames of overlap into the next, kind)
CL=[("app",0,APP-1,0,"x"),("b",0,96,10,"x"),("c",5,143,10,"x"),("d",0,107,9,"x"),("e",0,113,10,"x"),("f",0,242,12,"x"),("g",2,204,10,"x")]
T=[];pos=0;starts={}
def build():
    out=[]
    for n,(s,a,b,o,k) in enumerate(CL): out.append((s,a,b,o,k))
    return out
def main_seq():
    """yields callables, one per film frame, for the first long trip"""
    F=[]
    for s,a,b,o,k in CL:
        L=[(lambda s=s,f=f:get(s,f)) for f in range(a,b+1)]; starts[s]=len(F)
        if F and prev[0]:
            o_,k_=prev; tail=F[-o_:]; head=L[:o_]; J=[]
            for i in range(o_):
                w=ss((i+1)/(o_+1))
                if k_=="x": J.append(lambda A=tail[i],B=head[i],w=w:mix(A(),B(),w))
                else: J.append(lambda A=tail[i],B=head[i],w=w:np.clip(mix(A(),B(),w)+max(0,1-abs(w-.5)*2.2)*.55,0,1))
            F[-o_:]=J; starts[s]-=o_; F+=L[o_:]
        else: F+=L
        prev=(o,k)
    return F
prev=(0,"x"); A=main_seq(); trip0=APP; tripN=len(A)
def zip_trip(n,rev=False):
    """The whole journey again in n frames: each one averages a slice of it."""
    out=[]; src=range(trip0+40,tripN-6); m=len(src)
    for i in range(n):
        a=int(max(0,m*((i-1.)/n))); b=int(min(m,m*((i+2.)/n))); pick=np.linspace(a,b-1,10).astype(int)
        def f(pick=pick): return srgb(sum(lin(A[src[q]]()) for q in pick)/len(pick)*.48)
        out.append(f)
    return out
LK=sorted(os.listdir(f"{D}/look")) if os.path.isdir(f"{D}/look") else []; NL=[int(x[:5]) for x in LK]
look=lambda a,b:[(lambda f=f:get("look",f)) for f in range(a,b)]
import json; H=json.load(open(f"{D}/look.json")); F=list(A); mark={}
o=8; L=look(*H["look"]); tail=F[-o:]; F[-o:]=[(lambda A_=tail[i],B=L[i],w=ss((i+1)/(o+1)):mix(A_(),B(),w)) for i in range(o)]; mark["look"]=len(F)-o; F+=L[o:]
def join(X,n=3):
    global F
    t=F[-n:]; F[-n:]=[(lambda A_=t[i],B=X[i],w=(i+1)/(n+1):mix(A_(),B(),w)) for i in range(n)]; F+=X[n:]
mark["zip1"]=len(F)-3; join(zip_trip(H["zip"][0])); mark["behind"]=len(F)-3; join(look(*H["behind"])); mark["zip2"]=len(F)-3; join(zip_trip(H["zip"][1])); mark["you"]=len(F)-3; join(look(*H["you"]))
I=[(lambda f=f:get("i",f)) for f in range(0,234)]+[(lambda f=f:mix(get("i",f),get("j",f),ss((f-233)/12))) for f in range(234,246)]+[(lambda f=f:get("j",f)) for f in range(246,342)]; mark["rooms"]=len(F)-4; join(I,4)
mark["end"]=len(F); mark.update({k:v for k,v in starts.items()}); os.environ.get("COUNT") and (print(len(F)),sys.exit()); json.dump({k:round(v/24,3) for k,v in mark.items()},open(OUT.rsplit(".",1)[0]+"-marks.json","w"),indent=1); print(len(F),"frames",round(len(F)/24,2),"s",{k:round(v/24,2) for k,v in sorted(mark.items(),key=lambda q:q[1])})
if os.environ.get("COUNT"): sys.exit()
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{WW}x{HH}","-r","24","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-crf",os.environ.get("CRF","17"),"-preset",os.environ.get("PRESET","medium"),"-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
A_,B_=[int(v) for v in os.environ.get('PART',f'0 {len(F)}').split()]
for f in F[A_:B_]: p.stdin.write((np.clip(f(),0,1)*255+.5).astype(np.uint8).tobytes())
p.stdin.close(); p.wait()
