"""Small helpers shared by the sound scripts."""
import json, os, subprocess, urllib.request, urllib.error
import numpy as np
from scipy.signal import butter, sosfilt
SR=48000
def load(p): return np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",p,"-f","f32le","-ac","2","-ar",str(SR),"-"],capture_output=True).stdout,"<f4").reshape(-1,2)
db=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
bp=lambda x,a,b:sosfilt(butter(4,[a,b],"band",fs=SR,output="sos"),x,axis=0)
def post(path,body,out):
    """Asks ElevenLabs for one sound (this costs credits). Files that exist are kept."""
    if os.path.exists(out): return f"{out}: kept"
    r=urllib.request.Request("https://api.elevenlabs.io/v1/"+path,json.dumps(body).encode(),{"xi-api-key":os.environ["ELEVENLABS_API_KEY"],"Content-Type":"application/json"})
    try: d=urllib.request.urlopen(r,timeout=500).read()
    except urllib.error.HTTPError as e: return f"{out}: HTTP {e.code} {e.read()[:300].decode(errors='replace')}"
    open(out,"wb").write(d); return f"{out}: {len(d)//1024} KB"
