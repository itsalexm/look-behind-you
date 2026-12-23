// frames.mjs <out dir> <height> : the typed opening, and the reply that arrives one word at a time
import {open} from './shot.mjs';import fs from 'fs';const [,,D,HH]=process.argv,dpr=+HH/720,[b,p]=await open(dpr);
const S=async(d,i,o)=>{await p.evaluate(o=>set(o),o);await p.screenshot({path:`${D}/${d}/${String(i).padStart(5,'0')}.png`})};fs.mkdirSync(D+'/app',{recursive:true});fs.mkdirSync(D+'/look',{recursive:true});
const T='what happens when I press send',ss=x=>{x=Math.max(0,Math.min(1,x));return x*x*(3-2*x)};let at=[],t=.62,k=0;for(const c of T){at.push(t);t+=(c==' '?.075:.052)+[.012,-.01,.02,0,-.008,.016,.03][k++%7]}
const N=86,done=at.at(-1),CL=3.18;await p.evaluate(()=>window.q=1);
for(let i=0;i<N;i++){const s=i/24,n=at.filter(a=>a<=s).length,m=ss((s-(done+.12))/(CL-.12-done-.12)),x=760+(1070-760)*m,y=560+(383-560)*m-26*Math.sin(Math.PI*m),pr=s>=CL&&s<CL+.13?.92:1;await S('app',i,{t:s*1.4,txt:T.slice(0,n),car:n&&n<T.length?1:(s*1.9%1<.55?1:0),cur:s<CL+.30?[x-2,y]:null,press:pr})}
// the reply: starts tight on the word, eases out to the whole window
const V=async(i,o,z)=>{await p.evaluate(([z])=>{const b=document.body;const cx=422+HALF,cy=228.5;const w=z?z:1;b.style.transformOrigin='0 0';const k=Math.log(w)/Math.log(ZMAX),tx=638.7*k+cx*(1-k)-cx*w,ty=338*k+cy*(1-k)-cy*w;b.style.transform=`translate(${tx}px,${ty}px) scale(${w})`},[z]);await S('look',i,o)};
await p.evaluate(()=>{set({chat:1,rep:'Look'});const q=document.createRange();q.selectNodeContents(document.getElementById('rep'));window.HALF=q.getBoundingClientRect().width/2;window.ZMAX=9.45*40.3/HALF;document.documentElement.style.background='#181818'});const Z0=await p.evaluate(()=>ZMAX);let i=0;const A=40;
for(let j=0;j<A;j++){const u=Math.max(0,j-7)/22,e=u<1?(u<.5?4*u*u*u:1-Math.pow(-2*u+2,3)/2):1;await V(i++,{t:9+j/17,chat:1,rep:'Look',car:0},j<7?Z0*(1-.0062*(7-j)):Math.pow(Z0,1-e))}
const l=[0,i];for(let j=0;j<14;j++)await V(i++,{t:12+j/17,chat:1,rep:'Look behind',car:0},1);const be=[l[1],i];for(let j=0;j<24;j++)await V(i++,{t:13+j/17,chat:1,rep:'Look behind you.',car:0},1);const y=[be[1],i];
fs.writeFileSync(D+'/look.json',JSON.stringify({look:l,behind:be,you:y,zip:[30,13]}));await b.close()
