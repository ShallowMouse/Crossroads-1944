/* ---------- weight: nothing about a man starts or stops at once ---------- */
/* a damped spring towards a value: quick, smooth at both ends, never overshooting */
function damp_(o,k,to,w,dt){const v=k+'_v',x=o[k]-to,c=(o[v]||0)+w*x,e=exp(-w*dt);o[k]=to+(x+c*dt)*e;o[v]=((o[v]||0)-w*c*dt)*e;return o[k]}
const wrapA=a=>((a+PI)%(2*PI)+2*PI)%(2*PI)-PI;
/* the whole body comes round: feet and hips have to follow, so it gathers speed and slows again */
function swing_(s,w,dt,quick){const a=wrapA(w-s.yaw),om=quick?10:6.2,mx=quick?6.5:4.6;let v=s.yv||0;const ac=clamp(a*om*om-2*om*v,-70,70);v=clamp(v+ac*dt,-mx,mx);if(abs(a)<.004&&abs(v)<.05)v=0;s.yv=v;s.yaw+=v*dt}
/* coming to a stop takes a step or two */
function settle_(s,dt){const v=hypot(s.vx,s.vz);if(v>.12){const k=max(0,v-dt*8.5)/v;s.vx*=k;s.vz*=k;t3.set(s.x+s.vx*dt,s.y,s.z+s.vz*dt);pushOut(t3,.26,1.6);s.x=t3.x;s.z=t3.z;s.spd=lerp(s.spd,v*k,1-exp(-dt*18))}else{s.vx=s.vz=0;s.spd=lerp(s.spd,0,1-exp(-dt*10))}s.y=lerp(s.y,floorAt(s.x,s.z,s.y+.1),1-exp(-dt*18))}
/* nobody is shooting, and nobody has for a while */
const quiet_=s=>!s.see&&s.sup<.05&&G.t-(G.lastShot??-99)>7&&G.t-(s.sT??-99)>12;
/* how fast he goes: a dash under fire, a run in a fight, and at the sergeant's own pace when it is quiet_ */
function pace_(s){if(s.dash)return 5.3;const b=s.f=='us'?4.0:3.7;if(s.f!='us'||G.mode!='play'||(s.ord?.m||G.ord?.m||'follow')!='follow'||!quiet_(s))return b*(.94+.12*hashN(s.fid,91));const d=hypot(s.x-P.p.x,s.z-P.p.z);return d>24?4.0:clamp(P.spd*1.05+(d-8)*.16,1.35,4.0)*(.95+.1*hashN(s.fid,91))}
/* ---------- where he looks ----------
   The eyes go first and the body follows: at what he has seen, at a noise, where he is going; and in between at windows, flanks and the next man. */
function gaze_(s,dt){if(s.hy===undefined){s.hy=0;s.hp_=0;s.gzt=Math.random()*2;s.gzy=0;s.gzp=0}const run=s.spd>1;if((s.gzt-=dt)<0){const r=Math.random();s.gzt=run?RR(.5,1.5):RR(.7,3.2);s.gzy=0;s.gzp=0;s.gzw=null;if(s.sT!==undefined&&G.t-s.sT<5&&s.lx!==undefined&&r<.7)s.gzw=[s.lx,s.lz];else if(r<(run?.5:.28));else if(r<.72)s.gzy=(Math.random()<.5?-1:1)*RR(.35,1.15);else if(r<.86){s.gzy=rnd(.7);s.gzp=RR(.08,.30)}else if(s.f=='us'&&hypot(P.p.x-s.x,P.p.z-s.z)<7)s.gzw=[P.p.x,P.p.z];else{let b=null,bd=8;for(const q of soldiers)if(q!==s&&q.f==s.f&&!q.dead){const d=hypot(q.x-s.x,q.z-s.z);if(d<bd){bd=d;b=q}}if(b)s.gzw=[b.x,b.z]}}
 let y=s.gzy,p=s.gzp;if(s.gzw)y=wrapA(Math.atan2(s.gzw[0]-s.x,s.gzw[1]-s.z)-s.yaw);if(abs(y)>1.9)y=0;if(s.aim>.4||s.rl>0){y=0;p=s.rl>0?-.35:0}if(s.sup>1.0&&s.st=='hide'){y*=.4;p=-.28}
 /* and ahead of the body when he is turning */y+=clamp((s.yv||0)*.16,-.6,.6);damp_(s,'hy',clamp(y,-1.2,1.2),run?8:7,dt);damp_(s,'hp_',p,7,dt)}
/* ---------- breath, and never quite standing still ---------- */
function alive_(s,dt){s.puf=lerp(s.puf||0,clamp(s.spd/5+(s.sup||0)*.25),1-exp(-dt*(s.spd>2?.25:.06)));s.brp=(s.brp??Math.random()*6)+dt*(1.5+3.6*s.puf);s.swT=(s.swT??Math.random()*50)+dt}
/* not everyone moves at once: with the enemy about, the rest stay put and shoot while two or three go */
function mayMove(s){if(s.f!='us'&&s.f!='de'||G.mode!='play'||s.sup>.9)return true;if(!(s.kn&&s.kn.size)&&G.t-(G.lastShot??-99)>6)return true;let n=0;for(const q of soldiers)if(q!==s&&q.f==s.f&&!q.dead&&!q.rd&&q.st=='run'&&hypot(q.x-s.x,q.z-s.z)<35)n++;return n<(s.rush?5:s.f=='us'?4:2)||(s.mvW=(s.mvW||0)+1)>4&&!(s.mvW=0)}
