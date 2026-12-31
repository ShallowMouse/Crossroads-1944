/* What the game's logic needs from a browser, supplied outside one. The picture, the menus and the controls live in Godot. */
import fs from 'fs';import path from 'path';import devs from './ear/devs.cjs';import {parseHTML} from 'linkedom';import {fileURLToPath,pathToFileURL} from 'url';
const D=path.dirname(fileURLToPath(import.meta.url));export const DIR=D;
const g=globalThis;
const {document,window:w}=parseHTML(fs.readFileSync(path.join(D,'page.html'),'utf8'));
g.window=g;g.document=document;g.innerWidth=1920;g.innerHeight=1080;g.devicePixelRatio=1;
g.matchMedia=()=>({matches:false});
const L={};g.addEventListener=(t,f)=>{(L[t]??=[]).push(f)};g.removeEventListener=()=>{};
const DL={};document.addEventListener=(t,f)=>{(DL[t]??=[]).push(f)};
export const fire=(t,e={})=>{e.preventDefault??=()=>{};for(const f of L[t]||[])f(e)},fireD=(t,e={})=>{for(const f of DL[t]||[])f(e)};
const CV=document.getElementById('c'),CL={};CV.addEventListener=(t,f)=>{(CL[t]??=[]).push(f)};export const fireC=(t,e)=>{for(const f of CL[t]||[])f(e)};
let lockEl=null;export const mouse={want:false};Object.defineProperty(document,'pointerLockElement',{get:()=>lockEl});Object.defineProperty(document,'hidden',{get:()=>false});
CV.requestPointerLock=async()=>{if(lockEl===CV)return;lockEl=CV;mouse.want=true;setTimeout(()=>fireD('pointerlockchange'),0)};document.exitPointerLock=()=>{if(!lockEl)return;lockEl=null;mouse.want=false;setTimeout(()=>fireD('pointerlockchange'),0)};
/* a 2D canvas that swallows everything: painted textures were saved beforehand */
const swallow=()=>new Proxy(function(){},{get:(t,k)=>k==='getImageData'?(x,y,a,b)=>({data:new Uint8ClampedArray(a*b*4)}):k==='measureText'?()=>({width:10}):k===Symbol.toPrimitive?()=>0:swallowP,set:()=>true,apply:()=>swallowP});const swallowP=swallow();
const ce=document.createElement.bind(document);document.createElement=t=>{const e=ce(t);if(t==='canvas')e.getContext=k=>k==='2d'?swallowP:null;return e};document.getElementById('cmp').getContext=()=>swallowP;
/* saved settings */
const HOME=process.env.CR_DATA||path.join(process.env.APPDATA||path.join(process.env.HOME||'.','.config'),'Crossroads 1944 Godot');let store={};try{store=JSON.parse(fs.readFileSync(path.join(HOME,'settings.json'),'utf8'))}catch(e){}
/* anything that goes wrong is written down where the game can show it */
const LOGF=path.join(HOME,'logic.log');try{fs.mkdirSync(HOME,{recursive:true});fs.writeFileSync(LOGF,'')}catch(e){}const ce_=console.error.bind(console);console.error=(...a)=>{ce_(...a);try{fs.appendFileSync(LOGF,a.map(x=>x&&x.stack||String(x)).join(' ')+'\n')}catch(e){}};process.on('uncaughtException',e=>{console.error('stopped:',e);process.exit(1)});
g.localStorage=new Proxy(store,{set(t,k,v){t[k]=String(v);try{fs.mkdirSync(HOME,{recursive:true});fs.writeFileSync(path.join(HOME,'settings.json'),JSON.stringify(t))}catch(e){}return true}});
const AD=process.env.CR_ASSETS||path.join(D,'a');
g.fetch=async u=>{u=String(u);const p=u.startsWith('file:')?fileURLToPath(u):u.startsWith('a/')?path.join(AD,u.slice(2)):path.join(D,u);try{const b=await fs.promises.readFile(p);if(p.endsWith('.wasm'))return new Response(b,{headers:{'content-type':'application/wasm'}});return{ok:true,status:200,arrayBuffer:async()=>b.buffer.slice(b.byteOffset,b.byteOffset+b.length)}}catch(e){return{ok:false,status:404}}};
/* time moves only when Godot asks for a frame */
let now=1000,raf=[];g.requestAnimationFrame=f=>{raf.push(f);return raf.length};
export const frame=dt=>{now+=dt*1000;const q=raf;raf=[];for(const f of q)f(now)};
/* sound: the same Web Audio graph as before, played straight from this process */
if(process.env.CR_MUTE!=='1')try{const A=await import('node-web-audio-api');for(const k of Object.keys(A))if(k!=='default'&&k!=='mediaDevices'&&!(k in g))g[k]=A[k];g.AudioContext=A.AudioContext}catch(e){console.error('no sound:',e.message)}
/* which speakers or headphones to play through, and which microphones there are */
export const dev={out:[],inp:[],gone:false};export async function lookDevices(){try{const A=await import('node-web-audio-api');dev.out=await devs.list(A,'audiooutput');dev.inp=await devs.list(A,'audioinput')}catch(e){console.error('devices:',e.message)}return dev}
export const DEF='Windows default';const savedOut=()=>{try{return JSON.parse(store.cr44s||'{}').out}catch(e){}};if(savedOut()&&savedOut()!==DEF)await lookDevices();
/* a new sound engine on the chosen device; if that is unplugged, on the Windows default */
let LAT=process.env.CR_LAT||'balanced';try{(await import('os')).setPriority(-7)}catch(e){}
g.soundOn=(C,n,safe)=>{if(safe)LAT='playback';const d=n&&n!==DEF?dev.out.find(x=>x.name===n):null;dev.gone=!!n&&n!==DEF&&!d;if(d)try{return new C({sinkId:d.id,latencyHint:LAT})}catch(e){dev.gone=true;console.error('output:',e.message)}return new C({latencyHint:LAT})};
let swQ=Promise.resolve();export const soundTo=(c,n)=>swQ=swQ.then(async()=>{const d=n!==DEF?dev.out.find(x=>x.name===n):null;dev.gone=n!==DEF&&!d;try{await c.setSinkId(d?d.id:'');return!dev.gone}catch(e){console.error('output:',e.message);dev.gone=true;try{await c.setSinkId('')}catch(_){}return false}});
/* the soldiers' own words, made as they are needed in a process of their own */
if(process.env.CR_MUTE!=='1'){const{fork}=await import('child_process');let c=null,ok=null,n=0;const W=new Map();const up=new Promise(r=>{ok=r});try{c=fork(path.join(D,'voice.cjs'),[],{serialization:'advanced',stdio:['ignore','ignore','inherit','ipc']});c.on('message',m=>{if('ready'in m){ok(m.ready);if(!m.ready)console.error('voices:',m.err);return}const f=W.get(m.id);W.delete(m.id);f?.(m.err?null:m)});c.on('exit',()=>{ok(false);for(const f of W.values())f(null);W.clear();c=null});c.on('error',()=>ok(false))}catch(e){ok(false)}
g.desktop={voice:()=>up,speak:q=>new Promise(r=>{if(!c)return r(null);const id=++n;W.set(id,r);c.send({...q,id})}),quit(){}}}
/* the player's own voice, heard and understood in a process of its own; nothing is recorded to disk or sent anywhere */
{const{fork}=await import('child_process');let c=null,dv=null,f_=()=>{},last=null,open=false,fails=0;const say=m=>{try{c?.send(m)}catch(e){}};
const start=n=>{if(n&&!last&&c)say({names:n});last=n||last;if(c)return;try{c=fork(path.join(D,'ear','ear.cjs'),[],{serialization:'advanced',stdio:['ignore','ignore','inherit','ipc']});c.on('message',m=>f_(m));c.on('exit',k=>{c=null;f_({err:'listening stopped '+k});if(fails++<2&&open)setTimeout(()=>{start(last);say({open:true,dev:dv})},1500)});c.on('error',e=>f_({err:String(e)}));if(last)say({names:last})}catch(e){f_({err:String(e)})}};
g.desktop??={};g.desktop.ear={start,open:(o,d)=>{open=o;dv=d||null;say(o?{open:true,dev:dv}:{close:true})},mon:o=>say({mon:o}),talk:o=>say({talk:o}),on:f=>{f_=f},send:say}}
g.createImageBitmap=async()=>({width:4,height:4});
process.on('unhandledRejection',e=>console.error('rejected',e&&e.stack||e));
