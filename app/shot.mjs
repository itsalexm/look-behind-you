// Opens the app page in Chrome. `node app/shot.mjs tex` makes the four screens the Blender scenes use.
import {chromium} from 'playwright-core';
export async function open(dpr){const b=await chromium.launch({channel:'chrome',headless:true});const p=await b.newPage({viewport:{width:1280,height:720},deviceScaleFactor:dpr});await p.goto('file://'+import.meta.dirname+'/app.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);return[b,p]}
if(process.argv[2]=='tex'){const [b,p]=await open(2);const S=async(n,o)=>{await p.evaluate(o=>set(o),o);await p.screenshot({path:`${import.meta.dirname}/../blender/${n}.png`})};
const T='what happens when I press send';await S('tex_start',{t:0});await S('tex_send',{t:5,txt:T,car:0});await S('tex_look',{chat:1,rep:'Look',car:0});await S('tex_reply',{chat:1,rep:'Look behind you.',car:0});
console.log(await p.evaluate(()=>{set({chat:1,rep:'Look'});const q=document.createRange();q.selectNodeContents(document.getElementById('rep'));const a=q.getBoundingClientRect();set({});const b=document.getElementById('send').getBoundingClientRect();return JSON.stringify([a,b])}));await b.close()}
