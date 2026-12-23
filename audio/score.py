"""The music: one unbroken ElevenLabs take, never spliced. usage: score.py [number of takes]. Listen to them and keep the best one.
Take time is film time plus about a second. The big hit is written at 50.0 s, and mix.py slides the take so it lands on the reveal.
context_adherence "low" followed this plan better than "high"."""
import os, sys; os.chdir(os.path.dirname(os.path.abspath(__file__)))
from tools import post
from concurrent.futures import ThreadPoolExecutor
NEG=["harsh","shrill","piercing highs","noise","hiss","distortion","synth lead","8-bit","bells","glockenspiel","whistling","vocals","aggressive","silence","pause","sudden stop","tempo change","ticking clock","hi-hats"]
G=["instrumental warm cinematic film score, one continuous piece","120 BPM steady tempo throughout","key of D minor","one simple mysterious four-note theme from start to finish","felt piano","deep warm string orchestra","low pipe organ","french horns","round deep orchestral drums","recorded in a large hall, warm smooth highs","great production quality"]
Q=["drums","percussion","timpani","brass","full orchestra","loud"]
P=[(4000,["very quiet solo felt piano alone plays the four-note theme from the very first beat, intimate, curious"],Q),
 (8000,["one deep soft downbeat, then low strings and warm organ open up under the piano, falling, wonder, slowly growing"],[]),
 (10000,["pulsing cello ostinato drives forward, deep round drums, momentum builds steadily"],[]),
 (10000,["huge awe on the downbeat, wide pipe organ chords and full strings over the racing ostinato, a vast cathedral of sound"],[]),
 (8000,["drums and organ are gone, only quiet solo felt piano and one soft high string pad, floating in a night sky, tender, very quiet"],Q),
 (4000,["one long fast crescendo, rolling timpani and rising cellos"],[]),
 (6000,["very quiet again, one low held cello note and single sparse felt piano notes, uneasy, being watched, then swelling at the end"],Q),
 (8000,["the biggest and loudest moment of the whole piece crashes in on the downbeat, full orchestra, organ, horns, thundering warm drums, the theme, overwhelming, mind-bending"],[]),
 (4000,["everything is gone except the quiet solo felt piano theme from the beginning, very soft, warm, slowly rings"],Q)]
def go(k):
    ch=[{"text":f"[Part {i+1}]\n{{instrumental}}","duration_ms":ms,"positive_styles":s+[g for g in G if not(n and any(w in g for w in("organ","horns","drums","string orchestra")))],"negative_styles":NEG+n,"context_adherence":"low"} for i,(ms,s,n) in enumerate(P)]
    return post("music?output_format=mp3_48000_192",{"composition_plan":{"chunks":ch},"model_id":"music_v2_5"},f"score-{k}.mp3")
if __name__=="__main__":
    with ThreadPoolExecutor(2) as ex: [print(r,flush=True) for r in ex.map(go,range(1,1+int(sys.argv[1] if len(sys.argv)>1 else 3)))]
