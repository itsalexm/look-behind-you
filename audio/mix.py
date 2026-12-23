"""One uncut score take slid under the picture plus quiet real effects. usage: mix.py marks.json out.wav [take] [skip seconds]"""
import sys,os,json,numpy as np,soundfile as sf,subprocess
H=os.path.dirname(os.path.abspath(__file__)); A_=os.path.join(H,"_raw.wav")
from tools import load,bp,db,SR
from scipy.signal import butter,sosfiltfilt,sosfilt
M=json.load(open(sys.argv[1])); K=sys.argv[3] if len(sys.argv)>3 else "1"; T=M["end"]; N=int(T*SR); RM=M["rooms"]; HIT=RM+5.55; SKIP=float(sys.argv[4]) if len(sys.argv)>4 else 50.0-HIT
lp=lambda x,f,o=2:sosfiltfilt(butter(o,f,"low",fs=SR,output="sos"),x,axis=0); hp=lambda x,f:sosfilt(butter(2,f,"high",fs=SR,output="sos"),x,axis=0)
src=load(f"{H}/score-{K}.mp3").astype(float); a=int(SKIP*SR); mus=src[a:] if a>=0 else np.pad(src,((-a,0),(0,0))); mus=np.pad(mus,((0,max(0,N-len(mus))),(0,0)))[:N]; t=np.arange(N)/SR
mus*=np.minimum(1,np.minimum(t/.05,(T-t)/1.3))[:,None]; mus*=.10/np.sqrt((mus**2).mean()); mus-=.3*bp(mus,2500,6000)
fx=np.zeros((N+12*SR,2)); log=[]
def put(n,at,lv,top=4500,low=45,fi=.05,fo=.3,a=0,b=None,anchor="start",rate=1.,pan=0,rev=False):
    """lv = loudest tenth of a second, dB"""
    x=lp(hp(load(f"{H}/sfx/{n}.mp3").astype(float),low),top)
    if rate!=1: p=np.arange(0,len(x)-1,rate); x=np.stack([np.interp(p,np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    x=x[int(a*SR):None if b is None else int(b*SR)]; x=x[::-1].copy() if rev else x; w=np.sqrt(np.maximum(np.convolve((x**2).mean(1),np.ones(4800)/4800,"same"),0)); k=int(w.argmax()) if anchor=="loudest" else 0; q=np.arange(len(x))/SR
    x=x*(np.clip(q/fi,0,1)*np.clip((q[-1]-q)/fo,0,1))[:,None]*10**(lv/20)/w.max()*[1-max(0,pan),1+min(0,pan)]; i=int(at*SR)-k
    if i<0: x,i=x[-i:],0
    fx[i:i+len(x)]+=x; log.append((round(at,2),n,lv))
b,c,d,e,f,g,z1,z2,yo=[M[k] for k in("b","c","d","e","f","g","zip1","zip2","you")]
put("room-2",0,-40,1500,fo=1.,b=4.5); put("typing-1",.62,-32,1400,60,b=2.0,fo=.1); put("press-2",3.18,-25,1500,40,anchor="loudest",fi=.004,fo=.1)
put("dive-1",b+.1,-17,2500,fi=.25,fo=.8,b=2.8); put("wires-1",b+1.2,-21,2600,fi=.3,fo=.6)
put("dive-2",c-.35,-19,1400,fi=.2,fo=.8,b=2.4); put("sea-2",c-.1,-20,1600,fi=.5,fo=.8,b=5.9); put("whale-2",c+1.7,-17,2500,fi=.4,fo=1.)
put("servers-1",d-.2,-21,2600,fi=.4,fo=1.,b=4.0); put("tray-1",d+2.75,-23,2200,fi=.02,fo=.2,b=.7)
put("city-2",e-.2,-17,3000,fi=.4,fo=.8,b=4.7)
put("hall-2",f-.3,-24,900,fi=.5,fo=2.,b=8.); put("surge-1",g-.15,-15,2400,fi=.3,fo=1.2,anchor="loudest")
put("field-2",g+.3,-33,1500,60,fi=1.,fo=1.5); put("wires-2",g+6.4,-24,1600,fi=.6,fo=.8,rate=.9)
put("rush-1",z1+.55,-15,3000,anchor="loudest",fi=.1,fo=.4,rate=.75); put("rush-2",z2+.27,-14,3000,anchor="loudest",fi=.05,fo=.3)
put("room-1",yo-.2,-34,1600,fi=.4,fo=1.5,b=8.5); put("turn-1",RM+3.05,-24,3000,fi=.1,fo=.3); put("many-1",HIT-.1,-21,3000,fi=.2,fo=.8); put("sub-1",HIT,-13,700,30,fi=.004,fo=1.)
put("dive-1",HIT+2.6,-21,1400,fi=1.2,fo=1.2,rate=.8); put("room-2",T-3.0,-40,1500,fi=1.,fo=.02,b=3.0)
fx=fx[:N]; m=lp(mus+fx,10000,1); m*=np.minimum(1,np.minimum(t/.01,(T-t)/.03))[:,None]; sf.write(A_,m,SR,subtype="FLOAT"); None
L=float(subprocess.run(["ffmpeg","-hide_banner","-nostats","-i",A_,"-af","ebur128=framelog=quiet","-f","null","-"],capture_output=True,text=True).stderr.split("I:")[-1].split("LUFS")[0])
subprocess.run(["ffmpeg","-y","-v","error","-i",A_,"-af",f"volume={-15.5-L}dB,alimiter=limit=0.8:attack=6:release=120:level=false","-ar","48000","-c:a","pcm_s16le",sys.argv[2]]); os.remove(A_)
o=load(sys.argv[2]).mean(1); print("take",K,"skip",round(SKIP,2),"LUFS in",L); print("level per s",[int(db(o[i:i+SR])) for i in range(0,N-SR//2,SR)]); print("fx per s   ",[int(db(fx[i:i+SR].mean(1))) for i in range(0,N-SR//2,SR)])
