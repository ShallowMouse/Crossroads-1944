/* ---------- rank decides the job ----------
   US: a sergeant leads the rifle squad, a corporal seconds him or has the machine gun, a technician carries the radio, privates do the rest.
   New Zealand: the same with lance corporals. */
const rankOf=n=>{const a=String(n||'').split(' ')[0];return{'Capt.':7,'Lt.':6,'Sgt.':5,'Cpl.':4,'T/5':3.5,'L/Cpl.':3,'Pfc.':3,'Pvt.':2,'Rfn.':2}[a]??2},isNZ=()=>NAMES.some(n=>n.startsWith('Rfn'));
function byRank(l,r){const want={bar:[4,3,2,5,3.5],radio:[3.5,3,2,4,5],barmate:[3,2,3.5,4,5],rocket:[3,2,4,3.5,5]}[r]||[2];return l.sort((a,b)=>{const f=s=>{const i=want.indexOf(rankOf(s.man?.n));return i<0?9:i};return f(a)-f(b)})[0]}
/* ---------- what each man has on him ---------- one row of numbers for the picture: kit he carries, blacking left on his face, hair, rank */
const KITP={us:[[1,.62],[2,.80],[3,.78],[4,.68],[5,.62],[6,.58],[7,.70],[9,1],[10,1],[11,.78]],de:[[1,.72],[2,.80],[3,.86],[4,.68],[5,.46]]};
function kitOf(s){const n=s.fid,f=s.f=='us'||s.f=='de'?s.f:null;if(!f)return 0;let k=0;for(const[g,p]of KITP[f])if(hashN(n,40+g)<p)k+=2**g;if(f=='us'){const on=g=>floor(k/2**g)%2,off=g=>{if(on(g))k-=2**g};/* machine gun and carbine men carry no rifle clips; the radio takes the place of the bag */if(s.gun!='garand')off(1);if(s.role=='radio'&&!s.dead)off(3);if(s.f=='us'&&isNZ())return 0}return k}
/* burnt cork, or cocoa and oil, put on at the airfield: thick in the night, patchy by morning, a trace on a few six days on */
function paintOf(s){if(s.f!='us'||isNZ())return 0;const h=hashN(s.fid,61),h2=hashN(s.fid,62);if(G.D44)return(.62+.38*h)*(1-.30*min(1,(G.t||0)/900))*(h2<.90?1:0);if(G.GN)return 0;/* at Carentan: those who have not found water */return h2<.30?max(0,(.10+.20*h)*(1-.22*(G.ph||0))):0}
/* a strip down the middle, cut the week before the jump; the sides grow back a third of a millimetre a day */
function mohawkOf(s){if(s.f!='us'||isNZ()||hashN(s.fid,71)>.16)return 0;const day=G.D44?0:G.GN?20:6;return 1+min(9,.6+day*.35)}
/* ---------- a cigarette ---------- where and when there would have been one: on the aircraft, before an attack in daylight, in a lull, and when it is over. Never in the open at night */
const SMK_=s=>hashN(s.fid,81)<(s.f=='us'||s.f=='de'?.62:.4),darkOut=()=>G.D44?D44.st!='plane'&&D44.st!='done':SUN.y<.03;
function smokeTick(s,dt){if(s.dead||s.rd||!SMK_(s)||s.f!='us'&&s.f!='de'){s.cig=0;return}
 const fight=s.sup>.15||s.see||s.hits&&s.wp||s.st=='run'&&s.dash||s.st=='fire'||s.st=='mg'&&s.burst>0||s.gvu||G.t-(s.hotT??-99)<1;if(fight)s.hotT=G.t;
 if(s.cig>0){s.cig-=dt;if(darkOut()||fight){s.cig=0;s.cgW=RR(30,70);return}/* smoke off the end, and every few seconds a breath of it */if(!s.j)return;const a=s.j[2],fx=sin(s.yaw),fz=cos(s.yaw),d=hypot(a.x-cam.position.x,a.z-cam.position.z);if(d<26){if((s.cgA=(s.cgA||0)-dt)<0){s.cgA=.22;puff(a.x+fx*.16,a.y-.02,a.z+fz*.16,rnd(.03),.22,rnd(.03),.012,.05,1.6,.10,[.74,.76,.80])}if((s.cgB=(s.cgB??RR(1,4))-dt)<0){s.cgB=RR(5,10);for(let i=0;i<4;i++)puff(a.x+fx*.14,a.y-.03,a.z+fz*.14,fx*RR(.25,.6)+rnd(.08),RR(.02,.12),fz*RR(.25,.6)+rnd(.08),.03,.16,RR(1.4,2.4),.13,[.70,.72,.76])}}return}
 if((s.cgW=(s.cgW??RR(3,30))-dt)<0){const calm=G.D44?.st=='x'?0:G.calm>0||G.mode=='win'||G.t-(s.hotT??-99)>22&&G.t-(G.lastShot??-99)>9||G.D44&&D44.st=='plane'||s.f=='de'&&s.st=='idle'&&!s.alert;if(calm&&!darkOut()){s.cig=RR(150,260)}else s.cgW=RR(5,12)}}
function manRow(s,row){const o=(row*ROWT+63)*4;if(s.kitF!==s.fid+s.role+s.gun+s.dead){s.kitF=s.fid+s.role+s.gun+s.dead;s.kit=kitOf(s);s.moh=mohawkOf(s);s.gr=s.f!='us'?0:isNZ()?12+max(0,rankOf(s.man?.n)-2)|0:Math.floor(rankOf(s.man?.n)==3.5?8:rankOf(s.man?.n))}
 skD[o]=s.kit+(s.cig>0?4096:0);skD[o+1]=paintOf(s);skD[o+2]=s.moh||0;skD[o+3]=s.gr}
