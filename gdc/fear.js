/* ---------- fear ----------
   What frightens a man is being alone, being hunted, rounds he cannot place, friends going down next to him, and not being able to see. It comes on in a moment and takes minutes to leave.
   It is not shown with a picture on the screen: he feels it in his heart, his hands and his breath. */
let hbT=0,fnT=0,huT=12,huP=null,wdT=6;
function fearStep(dt){if(G.mode!='play'){P.fear=0;return}const f=P.fear??(P.fear=.12);if((fnT-=dt)<0){fnT=.25;let near=99,mates=0,foe=0;for(const s of soldiers){if(s.dead)continue;const d=hypot(s.x-P.p.x,s.z-P.p.z);if(s.f=='us'){if(s.rd||s.out){if(d<14)P.fear=min(1,f+.006)}else{near=min(near,d);if(d<22)mates++}}else if(s.f=='de'&&!s.out&&s.st!='yield'&&d<16&&!s.rd&&inView(s.x,s.y,s.z))foe=max(foe,1-d/16)}
  const dark=SUN.y<.03?.16:0,mist=(G.nt?.[0]||0)>.008?.12:0,alone=near>24?.24:mates<2?.10:0,hurt=clamp((70-P.hp)/70)*.35,rest=clamp(.06+dark+mist+alone+hurt+foe*.5+(P.sup||0)*.42);/* up fast, down slowly; slower still with nobody beside him */P.fear=clamp(P.fear+(rest>P.fear?(rest-P.fear)*.10:(rest-P.fear)*(mates>1?.016:.008)))}
 if((P.sup||0)>(P.su0||0)+.15)P.fear=min(1,P.fear+.05+.10*(P.sup-(P.su0||0)));P.su0=P.sup||0;
 /* his own heart, when there is reason to hear it */
 const q=clamp((P.fear-.42)/.58);hbT-=dt*(1.05+1.45*P.fear);if(hbT<0){hbT=1;if(q>.02){snd('heart',null,.10+.42*q,RR(.97,1.03));P.hbk=q}}P.hbk=(P.hbk||0)*exp(-dt*7);
 /* footfalls, weight and balance: the head is carried by a body */
 if(P.stepD<(P.sd0||0)&&P.spd>.6){P.ftS=-(P.ftS||1);P.hdv=(P.hdv||0)-(P.cr?.15:.25)*min(1.7,P.spd/3.2);P.hrv=(P.hrv||0)+P.ftS*.055*min(1.8,P.spd/3)}P.sd0=P.stepD;
 const sp=(x,v,k,c)=>{const a=-k*(P[x]||0)-c*(P[v]||0);P[v]=(P[v]||0)+a*dt;P[x]=(P[x]||0)+P[v]*dt};sp('hd_','hdv',150,16);sp('hr_','hrv',110,13);
 let dy=wrapA(P.yaw-(P.yw0??P.yaw));P.yw0=P.yaw;P.yrt=lerp(P.yrt||0,clamp(dy/max(dt,.004),-6,6),1-exp(-dt*9));const axl=clamp(((P.v.x-(P.vx0||0))*-sin(P.yaw)+(P.v.z-(P.vz0||0))*-cos(P.yaw))/max(dt,.004),-22,22);P.vx0=P.v.x;P.vz0=P.v.z;P.acl=lerp(P.acl||0,axl,1-exp(-dt*6));
 P.brc=(P.brc||0)+dt*(1.4+2.6*(1-P.stm)+2.2*P.fear);hunt(dt);wounded(dt)}
/* added to where the eye already is */
function headCam(){if(G.mode!='play')return;const a=1-.72*P.ads,t=G.t,f=P.fear||0,tr=f>.55?(f-.55)*.0055:0;cam.position.y+=(P.hd_||0)*a+sin(P.brc||0)*(.0022+.0045*(1-P.stm)+.0028*f)*a;cam.rotation.x+=((P.hd_||0)*.45-clamp(P.acl||0,-14,14)*.0011)*a-(P.hbk||0)*.0016+(rnd(tr)+sin(t*23)*tr*.5)*a;cam.rotation.z+=((P.hr_||0)*.55+(P.yrt||0)*.0055)*a+sin(t*19.3)*tr*.6*a;cam.rotation.y+=(P.hr_||0)*.10*a}
/* ---------- they come looking for you ----------
   Stay in one place too long and one or two of them will work round to where you were last seen. They do not shout about it. */
function hunt(dt){if((huT-=dt)>0)return;huT=4;if(!huP||hypot(P.p.x-huP[0],P.p.z-huP[1])>9){huP=[P.p.x,P.p.z,G.t];return}if(G.calm>0||G.D44||G.t-huP[2]<32||soldiers.some(s=>s.hunt&&!s.dead&&!s.out))return;const l=fighting('de').filter(s=>!s.rd&&!s.hs&&(s.gun=='kar'||s.gun=='mp40')&&s.kn&&s.kn.has(pl)&&nerve(s)>.45&&(d=>d>24&&d<95)(hypot(s.x-P.p.x,s.z-P.p.z))).sort((a,b)=>nerve(b)-nerve(a));if(fighting('de').length<4||!l.length)return;huP=[P.p.x,P.p.z,G.t];const n=l.length>2&&Math.random()<.5?2:1;for(let i=0;i<n;i++){const s=l[i];s.hunt=G.t;s.rush=true;s.fk=i?-(l[0].fk||1):Math.random()<.5?1:-1;s.st='plan';s.cyc=0;s.nv=min(1,nerve(s)+.2)}}
/* men who are down do not lie there quietly */
function wounded(dt){if((wdT-=dt)>0)return;wdT=RR(3.5,8);const l=soldiers.filter(s=>s.rd&&!s.dead&&(s.out||s.mode!='dazed')&&hypot(s.x-P.p.x,s.z-P.p.z)<55);if(!l.length)return;const s=l[Math.random()*l.length|0];if((s.cry||0)>G.t)return;s.cry=G.t+RR(7,16);say(s,(s.br||0)>6||s.hp<15?'x_moan':Math.random()<.45?'x_sob':'x_scream',{cd:5,v:.9})}
