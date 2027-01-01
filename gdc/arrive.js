/* ---------- nobody appears out of the air ----------
   Once you are in the field, a man may only come into being where you could not see him if you turned round, and he walks from there. */
const live0=()=>G.mode=='play'&&G.inP&&!G.D44;
const inView=(x,y,z)=>{const o=cam.position,d=hypot(x-o.x,z-o.z);if(d>230)return false;return clear(o.x,o.y,o.z,x,y+1.65,z)||clear(o.x,o.y,o.z,x,y+.9,z)||clear(o.x+.8,o.y,o.z+.8,x,y+1.65,z)};
function hidden_(tx,tz,r0,r1,dm){let b=null,bd=1e9;for(let i=0;i<90;i++){const a=Math.random()*6.283,r=r0+Math.random()*(r1-r0),[x,z]=snap(tx+cos(a)*r,tz+sin(a)*r);if(!inside(x,z,2)||hypot(x-P.p.x,z-P.p.z)<dm)continue;const q=hypot(x-tx,z-tz);if(q>=bd)continue;if(!inView(x,floorAt(x,z,H(x,z)+.4),z)){b=[x,z];bd=q}}return b}
const LATE=[];
/* true when he may stand where he is; otherwise he is moved out of sight and sent there on foot, or kept back until you look elsewhere */
function arrive(s){if(!live0())return true;const ok=!inView(s.x,s.y,s.z);if(ok&&(s.f!='us'||hypot(s.x-P.p.x,s.z-P.p.z)>9))return true;
 if(s.hs||s.gun=='mg'){LATE.push({s,t:G.t,ph:G.ph});return false}
 const us=s.f=='us',h=us?hidden_(P.p.x,P.p.z,9,60,9):hidden_(s.x,s.z,0,70,16)||hidden_(s.x,s.z,40,130,30);if(!h){LATE.push({s,t:G.t,ph:G.ph});return false}
 const tx=s.x,tz=s.z;s.x=h[0];s.z=h[1];s.y=floorAt(s.x,s.z,H(s.x,s.z)+.4);s.set=true;if(us){s.st='plan';s.t=RR(0,.6);s.alert=true}else if(!s.rush){const p=pathS(s,tx,tz);if(p&&p.length){s.path=p;s.st='run';s.t=40;s.stt=1;s.low=s.cv?.low??true}else s.st='plan'}return true}
/* those still waiting for you to look away, and those who are leaving */
function comings(dt){if((comings.t=(comings.t||0)-dt)>0)return;comings.t=.35;for(const q of LATE.splice(0)){const s=q.s;if(q.ph!==G.ph||G.t-q.t>50||!live0()||s.man&&s.man.s!==s)continue;
  if(s.hs||s.gun=='mg'){if(s.f!='us'&&hypot(s.x-P.p.x,s.z-P.p.z)<14)continue;if(inView(s.x,s.y,s.z))LATE.push(q);else soldiers.push(s);continue}
  const n=LATE.length;if(arrive(s))soldiers.push(s);else LATE.splice(n,LATE.length-n,q)}
 for(let i=soldiers.length-1;i>=0;i--){const s=soldiers[i];if(s.gone&&hypot(s.x-P.p.x,s.z-P.p.z)>7&&!inView(s.x,s.y,s.z))soldiers.splice(i,1)}}
