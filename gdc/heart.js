/* ---------- nerve ----------
   Every man has so much of it. Fire close by, friends hit beside him, his own wounds and being alone wear it down; mates near him, a quiet minute and his leader close by build it up again.
   A shaken man keeps his head down longer and shoots worse. A German who has had enough goes back, and one who cannot gives up. */
const nerve=s=>s.nv??(s.nv=s.f=='us'?.72+.26*(s.sk??.4):RR(.62,.98)),toughN=s=>s.f=='us'?1-.6*(s.sk??.4):1;
function shock(s,k){s.nv=clamp(nerve(s)-k*toughN(s))}
/* somebody has been hit: those who are near enough to see it feel it, on both sides */
function felt(s){for(const q of soldiers){if(q===s||q.dead||q.out)continue;const d=hypot(q.x-s.x,q.z-s.z);if(d>20)continue;if(q.f==s.f)shock(q,(s.st=='yield'?.10:.17)*(1-d/26)*(q.gun=='mg'?.7:1));else q.nv=clamp(nerve(q)+.03)}}
const heartens=(r,k)=>{for(const s of soldiers)if(s.f=='us'&&!s.dead&&hypot(s.x-P.p.x,s.z-P.p.z)<r)s.nv=clamp(nerve(s)+k)};
let nvT=0,nvN=0;function stepNerve(dt){if((nvT-=dt)>0)return;const e=.5;nvT=e;nvN=max(0,nvN-e);const L={us:fighting('us'),de:fighting('de')};
 for(const f of['us','de'])for(const s of L[f]){if(s.rd)continue;nerve(s);let m=0;for(const q of L[f])if(q!==s&&!q.rd&&hypot(q.x-s.x,q.z-s.z)<13)m++;const led=f=='us'&&G.mode=='play'&&hypot(P.p.x-s.x,P.p.z-s.z)<11;
  const top=(s.hits?.68:1)*(m||led?1:.78);let r=s.sup>1.6?-.022*toughN(s):s.sup>.6?-.008*toughN(s):.010+.004*min(m,3)+(led?.020:0);if(s.nv>top&&r>0)r=-.01;s.nv=clamp(s.nv+r*e*2);
  if(f=='us'){if(s.nv<.28&&!s.shk){s.shk=1;if(nvN<=0&&G.mode=='play'){nvN=25;note(s.nm+' is badly shaken. Stay near him, or steady him')}}else if(s.nv>.5)s.shk=0;continue}
  /* he has had enough: out of it, back the way he came, and a rest before he fights again */
  if(s.nv<.20&&s.gun!='mg'&&!s.vt&&(s.st=='hide'||s.st=='fire'||s.st=='plan')&&(s.brk||0)<2&&Math.random()<.22){const kn=s.lx!==undefined?[s.lx,s.lz]:[P.p.x,P.p.z],a=Math.atan2(s.x-kn[0],s.z-kn[1]);let c=null;for(const w of[0,.5,-.5,1,-1]){const[x,z]=snap(s.x+sin(a+w)*19,s.z+cos(a+w)*19);if(!inside(x,z,4))continue;const q=pickCover(s,x,z,11,true);if(q&&hypot(q.x-kn[0],q.z-kn[1])>hypot(s.x-kn[0],s.z-kn[1])+5){c=q;break}}
   if(c){s.brk=(s.brk||0)+1;G.ran=(G.ran||0)+1;s.cv=c;s.path=pathS(s,c.x,c.z);s.hs=c.up||null;s.st='run';s.t=12;s.dash=1;s.low=c.low;s.cyc=0;s.nv=.34}}}}
/* whether he brings himself to put his head up now */
function dares(s){const n=nerve(s);if(n>.5||s.gun=='mg'&&n>.25)return true;if(Math.random()<.25+n*1.4)return true;s.t=RR(1.2,3.2)*(1.4-n);return false}
/* ---------- the record of the fight ---------- */
const WHERE={h:'the head',c:'the chest',g:'the stomach',aL:'the left arm',aR:'the right arm',lL:'the left leg',lR:'the right leg',x:'shell splinters'};
function logStage(){const h=PH[G.ph];(G.rep??=[]).push([h.t.replace(/^.*?\d{4}\. /,''),Math.round(G.time-(G.rpT||0)),(G.dU||0)+G.lost-(G.rpU||0),(G.dD||0)-(G.rpD||0)]);G.rpT=G.time;G.rpU=(G.dU||0)+G.lost;G.rpD=G.dD||0}
/* what became of each man, and where */
function report(){const men=SQD.men.filter(m=>m.st!='you').map(m=>{const s=m.s,dead=m.st=='dead'||s?.dead,out=m.st=='out'||!dead&&s?.rd,w=WHERE[m.wp||s?.wp],at=m.at??(PH[G.ph]?PH[G.ph].t.replace(/^.*?\d{4}\. /,''):'');return[m.n,{bar:'Machine gun',barmate:'Ammunition',radio:'Radio',rocket:'Bazooka'}[s?.role||m.role]||'Rifle',dead?'Killed':out?'Wounded':s?.hits||m.wd?'Hit, stayed':'Unhurt',(dead||out)&&w?(w=='shell splinters'?'By ':'In ')+w:'',dead||out?at:'',m.kills,m.org?1:0]});
 return{st:[...(G.rep||[]),...(G.mode=='win'?[]:[[PH[G.ph].t.replace(/^.*?\d{4}\. /,''),Math.round(G.time-(G.rpT||0)),(G.dU||0)+G.lost-(G.rpU||0),(G.dD||0)-(G.rpD||0)]])],men,you:[G.shots||0,G.kills||0,G.lost||0,G.ran||0,soldiers.filter(s=>s.st=='yield'&&!s.dead).length,G.evac||0]}}
