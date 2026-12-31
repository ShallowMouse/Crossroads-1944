/* Understands spoken orders. The network says how likely every scrap of sound is at every moment; this looks for the order, out of all that make sense, that fits those sounds best. Everything stays on this computer. */
import fs from'fs';import path from'path';
const N=512,HOP=160,WIN=400,NM=80;
/* ---------- sound to the picture the network reads ---------- */
const hann=new Float64Array(N);for(let i=0;i<WIN;i++)hann[(N-WIN)/2+i]=.5-.5*Math.cos(2*Math.PI*i/(WIN-1));
const mel=(()=>{const f=h=>h<1000?h/(200/3):15+Math.log(h/1000)/(Math.log(6.4)/27),g=m=>m<15?m*200/3:1000*Math.exp((m-15)*Math.log(6.4)/27),top=f(8000),p=Array.from({length:NM+2},(_,i)=>g(top*i/(NM+1)));return Array.from({length:NM},(_,m)=>{const w=[];for(let k=0;k<=N/2;k++){const h=k*16000/N,v=Math.max(0,Math.min((h-p[m])/(p[m+1]-p[m]),(p[m+2]-h)/(p[m+2]-p[m+1])))*2/(p[m+2]-p[m]);if(v>0)w.push([k,v])}return w})})();
const COS=new Float64Array(N/2),SIN=new Float64Array(N/2);for(let i=0;i<N/2;i++){COS[i]=Math.cos(2*Math.PI*i/N);SIN[i]=-Math.sin(2*Math.PI*i/N)}
function fft(re,im){for(let i=1,j=0;i<N;i++){let b=N>>1;for(;j&b;b>>=1)j^=b;j^=b;if(i<j){let t=re[i];re[i]=re[j];re[j]=t;t=im[i];im[i]=im[j];im[j]=t}}for(let L=2;L<=N;L<<=1){const h=L>>1,s=N/L;for(let i=0;i<N;i+=L)for(let k=0;k<h;k++){const c=COS[k*s],d=SIN[k*s],a=i+k,b=a+h,x=re[b]*c-im[b]*d,y=re[b]*d+im[b]*c;re[b]=re[a]-x;im[b]=im[a]-y;re[a]+=x;im[a]+=y}}}
export function features(x){const T=1+Math.floor(x.length/HOP),o=new Float32Array(NM*T),pre=new Float64Array(x.length+N),re=new Float64Array(N),im=new Float64Array(N);for(let i=0;i<x.length;i++)pre[i+N/2]=x[i]-(i?.97*x[i-1]:0);
 for(let t=0;t<T;t++){for(let i=0;i<N;i++){re[i]=(pre[t*HOP+i]||0)*hann[i];im[i]=0}fft(re,im);for(let m=0;m<NM;m++){let s=0;for(const[k,v]of mel[m])s+=v*(re[k]*re[k]+im[k]*im[k]);o[m*T+t]=Math.log(s+2**-24)}}
 for(let m=0;m<NM;m++){let a=0,b=0;for(let t=0;t<T;t++)a+=o[m*T+t];a/=T;for(let t=0;t<T;t++)b+=(o[m*T+t]-a)**2;b=Math.sqrt(b/(T-1))+1e-5;for(let t=0;t<T;t++)o[m*T+t]=(o[m*T+t]-a)/b}return{o,T}}
/* ---------- the orders, as a net of words ---------- */
export function grammar(txt,names,tok){
 const R={},tops=[];for(const l of txt.split('\n')){if(!l.trim()||l[0]=='#')continue;let m=l.match(/^<(\w+)>\s*=\s*(.*)$/);if(m)R[m[1]]=m[2];else if(m=l.match(/^\{(\w+)\}\s*(.*)$/))tops.push([m[1],m[2].trim()])}
 R.name=names.map(n=>n.toLowerCase()).join('|');
 const parse=s=>{const q=s.match(/<\w+>|[()[\]|]|[^\s()[\]|<>]+/g);let i=0;const alt=()=>{const a=[seq()];while(q[i]=='|'){i++;a.push(seq())}return a.length>1?{a}:a[0]},seq=()=>{const l=[];while(i<q.length&&q[i]!='|'&&q[i]!=')'&&q[i]!=']'){const t=q[i++];if(t=='('){l.push(alt());i++}else if(t=='['){l.push({o:alt()});i++}else if(t[0]=='<')l.push({r:t.slice(1,-1)});else l.push({w:t})}return{s:l}};return alt()};
 const P={};for(const k in R)P[k]=parse(R[k]);
 /* joints with word links between them; empty links are closed over afterwards */
 let n=0;const eps=[],arc=[],node=()=>{eps.push([]);arc.push([]);return n++};
 const put=(e,a,b)=>{if(e.w)arc[a].push([e.w,b]);else if(e.r)put(P[e.r],a,b);else if(e.o){eps[a].push(b);put(e.o,a,b)}else if(e.a)for(const x of e.a)put(x,a,b);else{let c=a;e.s.forEach((x,i)=>{const d=i==e.s.length-1?b:node();put(x,c,d);c=d});if(!e.s.length)eps[a].push(b)}};
 const S=node(),ends=new Map(),tag=[];for(const[k,t]of tops){const a=node(),b=node();eps[S].push(a);const n0=n;put(parse(t),a,b);tag.push([a,n0,n,k]);ends.set(b,k)}
 const clo=a=>{const s=new Set([a]),q=[a];while(q.length)for(const b of eps[q.pop()])if(!s.has(b)){s.add(b);q.push(b)}return[...s]};
 /* every way a word can be spelt out in the network's own pieces */
 const cache={},spell=w=>cache[w]??=(()=>{const t='▁'+w,l=[];for(let i=0;i<t.length;i++)for(let j=i+1;j<=t.length;j++){for(const id of tok.get(t.slice(i,j))||[])l.push([i,j,id])}return{l,n:t.length}})();
 /* pieces: token, which pieces may follow, whether an order may stop here */
 const id=[],nx=[],fin=[],word=[],first=new Array(n);const wa=[];for(let a=0;a<n;a++){first[a]=[];for(const[w,b]of arc[a]){const sp=spell(w),base=id.length;sp.l.forEach(([i,j,t])=>{id.push(t);nx.push([]);fin.push(null);word.push(j==sp.n?w:null)});sp.l.forEach(([i,j],x)=>{if(i==0)first[a].push(base+x);if(j<sp.n)sp.l.forEach(([p],y)=>{if(p==j)nx[base+x].push(base+y)});else wa.push([base+x,b])})}}
 const C=new Map();const cl=a=>{if(!C.has(a)){const s=clo(a);C.set(a,{f:s.flatMap(x=>first[x]),e:s.find(x=>ends.has(x))})}return C.get(a)};for(const[x,b]of wa){const c=cl(b);nx[x]=c.f;if(c.e!==undefined)fin[x]=ends.get(c.e)}
 return{id:Int32Array.from(id),nx:nx.map(a=>Int32Array.from(a)),fin,word,start:Int32Array.from(cl(S).f)}}
/* what is said most is believed first */
const PRI={go:0,hold:.5,follow:.8,cover:.3,cease:.5,fire:.8,nade:1,smoke:2,mortar:1.2,medic:1.5,down:.8,tank:1,flank:1,spot:-1.2,thanks:-2,yes:-2.5,calm:-1.5,reload:.8};
/* best order for this stretch of sound: [score per moment against the freest reading, kind, words] */
export function decode(lp,T,V,G,o={}){const M=G.id.length,B=V-1,pen=o.pen??-.9,beam=o.beam??22;let on=new Float32Array(M).fill(-1e9),bl=new Float32Array(M).fill(-1e9),hOn=new Array(M).fill(null),hBl=new Array(M).fill(null),on2=new Float32Array(M),bl2=new Float32Array(M),h1=new Array(M),h2=new Array(M),free=0,sil=0,live=[];
 for(let t=0;t<T;t++){const q=t*V;let fb=-1e9;for(let i=0;i<V;i++)if(lp[q+i]>fb)fb=lp[q+i];free+=fb;const b=lp[q+B];on2.fill(-1e9);bl2.fill(-1e9);let best=-1e9;const act=[];const see=new Set(live);const add=m=>{if(!see.has(m)){see.add(m);live.push(m)}};
  for(const m of live.slice()){const a=on[m],c=bl[m],p=lp[q+G.id[m]];if(a+p>on2[m]){on2[m]=a+p;h1[m]=hOn[m]}if(a>c){if(a+b>bl2[m]){bl2[m]=a+b;h2[m]=hOn[m]}}else if(c+b>bl2[m]){bl2[m]=c+b;h2[m]=hBl[m]}
   const w=G.word[m];for(const k of G.nx[m]){const same=G.id[k]==G.id[m],s=same?c:Math.max(a,c);if(s<-1e8)continue;const v=s+lp[q+G.id[k]]+(w?pen:0);if(v>on2[k]){on2[k]=v;const h=same||c>=a?hBl[m]:hOn[m];h1[k]=G.word[k]?[G.word[k],h]:h;add(k)}}}
  for(const k of G.start){const v=sil+lp[q+G.id[k]]+pen;if(v>on2[k]){on2[k]=v;h1[k]=G.word[k]?[G.word[k],null]:null;add(k)}}sil+=b;
  for(const m of live)best=Math.max(best,on2[m],bl2[m]);const keep=[];for(const m of live)if(Math.max(on2[m],bl2[m])>best-beam)keep.push(m);else{on2[m]=bl2[m]=-1e9}live=keep;[on,on2]=[on2,on];[bl,bl2]=[bl2,bl];[hOn,h1]=[h1,hOn];[hBl,h2]=[h2,hBl]}
 let bs=-1e9,bm=-1,bh=null;const alt=new Map();for(const m of live)if(G.fin[m]){const s=Math.max(on[m],bl[m])+(PRI[G.fin[m]]||0),h=on[m]>bl[m]?hOn[m]:hBl[m];if(s>(alt.get(G.fin[m])??-1e9))alt.set(G.fin[m],s);if(s>bs){bs=s;bm=m;bh=h}}if(bm<0)return null;const w=[];for(let h=bh;h;h=h[1])w.unshift(h[0]);const second=[...alt.entries()].filter(e=>e[0]!=G.fin[bm]).sort((a,b)=>b[1]-a[1])[0];
 return{kind:G.fin[bm],words:w,cost:(free-bs)/Math.max(1,w.join('').length),gap:second?bs-second[1]:99,second:second?.[0]}}
export async function load(dir,names){const ort=await import('onnxruntime-web');ort.env.wasm.numThreads=Math.min(4,Math.max(1,(await import('os')).cpus().length>>1));ort.env.logLevel='error';const s=await ort.InferenceSession.create(fs.readFileSync(path.join(dir,'model.int8.onnx')),{executionProviders:['wasm']});
 const tok=new Map(),inv=[],mute=[];for(const l of fs.readFileSync(path.join(dir,'tokens.txt'),'utf8').split('\n')){const i=l.lastIndexOf(' ');if(i>0){const k=l.slice(0,i);if(k[0]=='<')continue;const n=+l.slice(i+1);inv[n]=k;if(/^[▁]?[^\w▁']+$/.test(k)||k=='▁')mute.push(n);const c=k.toLowerCase();if(!tok.has(c))tok.set(c,[]);tok.get(c).push(n)}}
 const G=grammar(fs.readFileSync(path.join(dir,'orders.txt'),'utf8'),names,tok);
 return{G,async hear(x){/* 16 kHz */let pk=0;for(const v of x)pk=Math.max(pk,Math.abs(v));const{o,T}=features(x);const r=await s.run({audio_signal:new ort.Tensor('float32',o,[1,NM,T]),length:new ort.Tensor('int64',BigInt64Array.from([BigInt(T)]),[1])}),l=r.logprobs,[,n,V]=l.dims;for(let t=0;t<n;t++){let b=l.data[t*V+V-1];for(const m of mute)b=Math.max(b,l.data[t*V+m]);l.data[t*V+V-1]=b}const g=decode(l.data,n,V,G)||{kind:null,words:[],cost:9};let p=-1,f='';for(let t=0;t<n;t++){let b=0,bv=-1e9;for(let i=0;i<V;i++){const v=l.data[t*V+i];if(v>bv){bv=v;b=i}}if(b!=p&&b!=V-1)f+=inv[b]??'?';p=b}g.free=f.replace(/▁/g,' ').trim();g.peak=pk;return g}}}
