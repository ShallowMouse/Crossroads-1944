/* ---------- Bellevue Spur, Passchendaele, 12 October 1917 ----------
   The ground had no features left by then, so no map of it would mean anything: shell holes lip to lip, most of them full of water, a stream turned to a swamp, a track of boards, and on the slope above it wire and concrete.
   Those things are always here. Where they lie is different each time, because he could not have told you. */
const BV=(()=>{let a=((+process.env.CR_MEM||+process.env.CR_SEED||Date.now()%1e6)*9973)>>>0;const r=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296},q=(x,y)=>x+(y-x)*r();
 const z0=q(2,34),z1=q(0,36),z2=q(-4,40),ph=q(0,6),duck=[];for(let i=0;i<=11;i++){const t=i/11;duck.push([-168+t*104,z0+(z1-z0)*t+Math.sin(t*9+ph)*3.2+q(-.8,.8)])}
 const end=duck[11],farm=[q(-34,-24),z1+q(-7,7)],wx=q(6,14),st={p:q(0,6),w:q(5,8),x:q(-112,-100)};
 const box=[];for(let i=0;i<4;i++)box.push([wx+q(17,30),-38+i*36+q(-9,9),PI/2+q(-.25,.25)]);
 const belt=[];for(const[o,n]of[[0,0],[7.5,1]]){let z=-60;while(z<94){const l=q(13,24),gap=n&&r()<.35?q(1.8,3):0;belt.push([wx+o+Math.sin(z*.05+ph+n)*3,z,wx+o+Math.sin((z+l)*.05+ph+n)*3,Math.min(95,z+l)]);z+=l+gap}}
 const seg=(L,x,z)=>{let m=99;for(let i=1;i<L.length;i++){const[a,b]=L[i-1],[c,d]=L[i],ex=c-a,ez=d-b,t=clamp(((x-a)*ex+(z-b)*ez)/(ex*ex+ez*ez));m=min(m,hypot(x-a-ex*t,z-b-ez*t))}return m};
 const hole=[],g=new Map(),key=(x,z)=>floor(x/8)*1000+floor(z/8);for(let i=0;i<3700;i++){const x=q(-188,118),z=q(-76,112),R=r()<.10?q(3,5.2):q(.9,2.6),d=seg(duck,x,z);if(d<R*.55+.5||box.some(b=>hypot(b[0]-x,b[1]-z)<R+5))continue;const h=[x,z,R,R*q(.30,.50)*(R>3?.8:1)];hole.push(h);for(let i=floor((x-R*1.7)/8);i<=floor((x+R*1.7)/8);i++)for(let j=floor((z-R*1.7)/8);j<=floor((z+R*1.7)/8);j++){const k=i*1000+j;(g.get(k)||g.set(k,[]).get(k)).push(h)}}
 return{q,r,duck,end,farm,wx,st,box,belt,hole,g,seg,z2,hr:q(5.95,6.25),mist:q(.0085,.0135),at:(x,z)=>g.get(key(x,z))||[]}})();
const RD=[[[-420,0],[-420,20]]],RH=[[0,0]],RW=[2],RS=[[-420,0,-420,20,0,0,0,2]],CR=[],MAINW=[],TENW=[],DEMW=[],NTEN=0;
const rq={d:0,h:0,k:0,t:0,s:0};function road(x,z){rq.d=hypot(x+420,z-10);rq.h=0;rq.k=0;return rq}
const poly=()=>false,TOWN=()=>0,way18=()=>0;
const streamD=(x,z)=>abs(x-BV.st.x-7*sin(z*.045+BV.st.p)-3*sin(z*.13))-BV.st.w;
BV.bh=b=>b[3]??=-2.1+10.2*ss(-98,78,b[0])+(fbm(b[0]*.03+30,b[1]*.03+80,3)-.5)*1.9-.35;
function H0(x,z){let y=-2.1+10.2*ss(-98,78,x)+2.2*ss(-112,-180,x)+(fbm(x*.03+30,z*.03+80,3)-.5)*1.9+(fbm(x*.22+3,z*.22+8,2)-.5)*.34;y=lerp(y,-4.1,ss(3.5,-1.5,streamD(x,z)));
 const bd=BV.seg(BV.duck,x,z);if(x<-60)y=lerp(y,max(y,-2.75),ss(2.2,.9,bd));
 for(const b of BV.box){const X=x-b[0],Z=z-b[1],d=hypot(X,Z);if(d<11){const lx=X*cos(b[2])-Z*sin(b[2]),lz=X*sin(b[2])+Z*cos(b[2]),o=max(abs(lx)-2.9,abs(lz)-2.1),g=BV.bh(b);y=lerp(g,y,ss(3.5,8,o));if(o>-.1)y+=ss(6.5,.35,o)*(lz<-1.9&&abs(lx)<2.6?.30:lz>1.6&&lx>.6?.1:1.75)}}
 let up_=0,dn=0;for(const c of BV.at(x,z)){const e=hypot(x-c[0],z-c[1])/c[2];if(e<1.7){const k=x<-60?ss(.5,1.4,bd):1;if(e<1)dn+=c[3]*(1-e*e)*k;up_+=(e<1?.20*e*e:.20*max(0,1-(e-1)/.7))*k}}y+=.42*(1-exp(-up_/.42))-1.7*(1-exp(-dn/1.7));
