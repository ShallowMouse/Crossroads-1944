// Listens for the squad leader. Runs beside the game in its own process: a microphone that misbehaves cannot stop the game.
// The microphone is opened only when the game asks. Sound is thrown away unless the talk key is held, and nothing is saved or sent anywhere.
const path=require('path');const send=m=>{try{process.connected&&process.send(m,()=>{})}catch(e){}};process.on('error',()=>process.exit());process.on('disconnect',()=>process.exit());
let E=null,M=null,talk=false,mon=false,want=null,buf=[],pre=[],preN=0,rate=48000;
const flat=l=>{let n=0;for(const b of l)n+=b.length;const o=new Float32Array(n);n=0;for(const b of l){o.set(b,n);n+=b.length}return o};
/* down to 16 kHz with a proper low-pass, so hiss above it does not fold back in */
function down(x,r){if(r===16000)return x;const k=r/16000,n=Math.floor(x.length/k),o=new Float32Array(n),W=Math.ceil(12*Math.max(1,k)),c=Math.min(1,1/k)*.92;for(let i=0;i<n;i++){const p=i*k,a=Math.max(0,Math.ceil(p-W)),b=Math.min(x.length-1,Math.floor(p+W));let s=0,g=0;for(let j=a;j<=b;j++){const d=j-p,w=.5+.5*Math.cos(Math.PI*d/W),v=(d===0?1:Math.sin(Math.PI*d*c)/(Math.PI*d*c))*w;s+=x[j]*v;g+=v}o[i]=s/(g||1)}return o}
function frame(d,m){if(talk||mon)send({lv:m});if(talk)buf.push(d);else{pre.push(d);preN+=d.length;while(pre.length>1&&preN-pre[0].length>rate*.35)preN-=pre.shift().length}}
function open(dev){dev=dev||null;if(M){if(dev===want)return;shut()}want=dev;const c=M=require('child_process').fork(path.join(__dirname,'mic.cjs'),dev?[dev]:[],{serialization:'advanced',stdio:['ignore','ignore','inherit','ipc']});
  c.on('message',m=>{if(M!==c)return;if(m.d)frame(m.d,m.m);else{if(m.mic)rate=m.rate;send(m)}});c.on('error',()=>{});c.on('exit',k=>{if(M===c){M=null;send({mic:false,err:'the microphone stopped '+k})}})}
function shut(){const c=M;M=null;buf=[];pre=[];preN=0;talk=false;c?.kill()}
process.on('exit',()=>M?.kill());
let loud=null;
async function done(x){if(x.length<16000*.22)return send({heard:{kind:null,short:true}});let l=0,k=0;const F=320,e=[];for(let i=0;i+F<=x.length;i+=F){let s=0;for(let j=0;j<F;j++)s+=x[i+j]**2;e.push(Math.sqrt(s/F))}const so=[...e].sort((a,b)=>b-a);for(let i=0;i<Math.max(4,so.length*.2|0)&&i<so.length;i++){l+=so[i];k++}l=20*Math.log10(l/k+1e-7);
  if(so[0]<1e-5)return send({heard:{kind:null,dead:true}});const n=Math.min(x.length,16000*9),y=x.length>n?x.slice(0,n):x;let pk=0;for(const v of y)pk=Math.max(pk,Math.abs(v));const g=pk>0?.6/pk:1,q=new Float32Array(y.length+4800);for(let i=0;i<y.length;i++)q[i+2400]=y[i]*g;
  if(!E)return send({heard:{kind:null,wait:true}});const t=Date.now(),r=await E.hear(q);/* how loud against his own usual voice: shouting carries, a whisper does not */const rel=loud===null?0:l-loud;if(r.kind&&r.cost<3.2)loud=loud===null?l:loud+(l-loud)*.2;send({heard:{kind:r.kind,words:r.words,cost:r.cost,gap:r.gap,free:r.free,rel,ms:Date.now()-t}})}
process.on('message',async m=>{try{if(m.names)await(E?null:import('./ear.mjs').then(x=>x.load(path.join(__dirname),m.names)).then(e=>{E=e;send({ready:true})}).catch(e=>send({ready:false,err:String(e&&e.stack||e)})));
  if(m.open)open(m.dev);if(m.close)shut();if('mon'in m)mon=m.mon;
  if(m.talk===true&&!talk){buf=pre;pre=[];preN=0;talk=true}if(m.talk===false&&talk){setTimeout(()=>{talk=false;const x=flat(buf);buf=[];if(!M)return send({heard:{kind:null,off:true}});done(down(x,rate)).catch(e=>send({heard:{kind:null,err:String(e&&e.stack||e)}}))},140)}
  if(m.wav)done(down(Float32Array.from(m.wav),m.rate))}catch(e){send({err:String(e&&e.stack||e)})}});
