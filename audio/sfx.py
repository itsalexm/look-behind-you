"""Real-sounding effects from ElevenLabs. Existing files are kept."""
import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from tools import post
from concurrent.futures import ThreadPoolExecutor
os.makedirs("sfx",exist_ok=True)
S={"typing":("soft typing on a quiet laptop keyboard, close, warm, gentle, short sentence typed at a steady pace, room is silent",3,.6),
 "press":("one single soft laptop trackpad press, close, low and warm",.6,.6),
 "dive":("deep smooth cinematic drop, low airy whoosh falling into something huge, warm bass, no whistle, no hiss",3.5,.5),
 "wires":("smooth deep electric hum gliding past, warm low energy passing by, no crackle, no buzz",4,.5),
 "sea":("deep underwater ambience, inside the ocean, low muffled warm rumble, slow currents, no bubbles",7,.5),
 "whale":("a humpback whale song close by underwater, one long low haunting moan, deep, echoing",5,.6),
 "servers":("inside a huge data center aisle, steady deep warm fan hum moving past, smooth, no beeps",5,.5),
 "tray":("a heavy metal server drawer slides out on smooth rails, low and solid",1.6,.6),
 "city":("flying fast low over a vast machine city, deep airy rush, warm low hum swelling, no whistle",5,.5),
 "hall":("gigantic dark cathedral hall resonance, deep warm air, very low slow breathing tone",10,.4),
 "surge":("deep warm energy surge rising and releasing, low cinematic swell, soft, no crackle, no hiss",3,.5),
 "field":("quiet open field at night, very soft low wind, wide and calm, no insects",8,.5),
 "rush":("everything rushes past very fast in one second, deep airy whoosh, warm, no whistle",1.5,.6),
 "room":("small cozy room at night, very soft computer fan and warm room tone",9,.4),
 "turn":("someone slowly turns around in a fabric office chair, soft cloth and plush rustle, very close",2,.6),
 "many":("hundreds of soft plush bodies turning around at once in a huge space, a wide soft cloth rustle spreading outwards like a wave",4,.6),
 "sub":("one deep soft cinematic bass drum hit, felt mallet on a huge concert drum in a large hall, warm long tail",3,.6)}
def go(a):
    n,k=a;t,d,i=S[n]; return post("sound-generation?output_format=mp3_44100_192",{"text":t,"duration_seconds":d,"prompt_influence":i,"model_id":"eleven_text_to_sound_v2"},f"sfx/{n}-{k}.mp3")
if __name__=="__main__":
    with ThreadPoolExecutor(3) as ex: [print(r,flush=True) for r in ex.map(go,[(n,k) for n in S for k in (1,2)])]
