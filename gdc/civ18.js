/* ---------- the people of Le Quesnoy ----------
   Thousands had stayed in their cellars. They came to the windows while the last shots were still being fired, and out into the street with
   flags when the garrison gave in. The men of fighting age had been away since 1914, so the men here are old. They are never targets: they show
   themselves only where the fighting has passed, and drop out of sight when anyone fires. */
const CIV=[];let cvT=0,cvN=0,cvS=-9;const cvPick=a=>a[floor(Math.random()*a.length)];
function civOff(){for(const c of CIV)if(c.flag)scene.remove(c.flag);CIV.length=0;cvT=0;cvN=0;cvS=-9}
function civNew(x,z,y,yaw){const w=cvN++%5==1||cvN%5==4?'cm':'cw',c=new Soldier(w,x,z,'kar',{armed:false,st:'civ',civ:1});c.y=y;c.yaw=c.yt=yaw;c.quiet=true;c.ha=[V(0,-.47,0),V(0,-.47,0)];if(w=='cw'&&Math.random()<.4)c.hat=false;
 /* no two dressed out of the same cloth */const t=RR(.72,1.25),k=RR(-.12,.12);faceNew(c);c.tone=[t*(1+k),t,RR(.58,.76)];c.fv=[R()*R()*1.3,R()*R()*1.3];c.act='';c.aT=RR(0,2);CIV.push(c);return c}
function civFlag(c){const g=new T.PlaneGeometry(.40,.27,8,3),p=g.attributes.position,C=new Float32Array(p.count*3);for(let i=0;i<p.count;i++){const u=(p.getX(i)+.2)/.4;_c.set(u<.34?'#233f7d':u<.67?'#e4dfd2':'#a52a2a');C.set([_c.r,_c.g,_c.b],i*3);p.setZ(i,sin(u*6)*.022*u);p.setY(i,p.getY(i)-u*u*.05)}g.setAttribute('color',new T.BufferAttribute(C,3));g.translate(.20,0,0);g.computeVertexNormals();
 const m=std({vertexColors:true,side:T.DoubleSide,roughness:.9}),o=new T.Group(),f=new T.Mesh(g,m);f.position.set(0,.42,0);o.add(new T.Mesh(rod(V(0,-.10,0),V(0,.57,0),.006,'#6b5a40',6),m),f);o.fl=f;scene.add(o);c.flag=o}
/* what the arms are doing: called from the pose, before the elbows are worked out */
function civArms(s,g,gF,gL,L,F,che,gw,dt){const j=s.j,t=G.t*1+s.ph*.0+s.home.x;s.act_??='';const k=1-exp(-dt*7);for(const i of[7,8]){const q=i-7,sd=q?-1:1,sh=j[i==7?3:4],o=t1,a=g[q?13:12],b=g[q?9:8];
  /* as they hang, or swing when walking */o.copy(L).multiplyScalar(sd*.07).addScaledVector(F,.06);o.y=-.47;t2.copy(gF).multiplyScalar(a[0]-b[0]).addScaledVector(gL,a[2]-b[2]);t2.y=a[1]-b[1];o.lerp(t2,gw);
  const A=s.act;if((A=='wave'||A=='flag')&&q){const w=sin(t*(A=='flag'?5:7.5));o.copy(L).multiplyScalar(-.16-.13*w).addScaledVector(F,.14);o.y=.43-.04*abs(w)}
  else if(A=='cheer'){const w=abs(sin(t*4.6+q*.5));o.copy(L).multiplyScalar(sd*(.15+.03*w)).addScaledVector(F,.10);o.y=.36+.14*w}
  else if(A=='clasp'){o.copy(che).sub(sh).addScaledVector(F,.25).addScaledVector(L,sd*.035);o.y-=.12-.015*sin(t*2)}
  else if(A=='reach'){o.copy(L).multiplyScalar(sd*-.03).addScaledVector(F,.44);o.y=-.12+.03*sin(t*3+q)}
  s.ha[q].lerp(o,k);j[i].copy(sh).add(s.ha[q])}}
function civLook(c,x,z,dt){const a=Math.atan2(x-c.x,z-c.z);let d=(a-c.yaw+PI)%(2*PI);if(d<0)d+=2*PI;d-=PI;c.yaw+=clamp(d,-3.4*dt,3.4*dt)}
/* hit: he falls in the street like anyone else, and the rest run for their doors */
function civHit(c,byP){const i=CIV.indexOf(c);if(i<0)return;CIV.splice(i,1);if(c.flag){scene.remove(c.flag);c.flag=null}c.armed=false;c.st='civ';c.path=[];c.out=true;soldiers.push(c);cellarLoad();for(let k=0;k<3;k++)later(.15+k*.55,()=>{const a=CIV[k]||c,n='cel_bang'+(k%3);if(BUF[n])snd(n,a.j[2].clone(),1.5,1)});
 for(const o of CIV)if(!o.win&&!o.flee){o.flee=1;o.act='clasp';o.sp=RR(2.9,3.9);o.g=null;o.exit=null;o.path=o.dr?G.path(o.x,o.z,o.dr[0],o.dr[1]).filter(p=>!p[2]):[]}G.cvQ=G.t;if(byP)crime();}
/* somebody at an upstairs window */
const winAt=w=>{const h=HOUSES[w.h];if(!h||w.k<1)return null;const f=h.f,c=cos(f.a),s=sin(f.a),at=o=>{const lx=w.lx+(w.ax?w.out*o:0),lz=w.lz+(w.ax?0:w.out*o);return[f.x+lx*c+lz*s,f.z-lx*s+lz*c]},[x,z]=at(-.46),[ox,oz]=at(3);return{x,z,ox,oz,y:f.y+w.k*h.h,w}};
function civPeep(n,r){const L=[];for(const w of WINS){const q=winAt(w);if(!q||!inside(q.ox,q.oz,1)||road(q.ox,q.oz).d>7)continue;const d=hypot(q.x-P.p.x,q.z-P.p.z);if(d>r||d<5||CIV.some(c=>c.win&&hypot(c.x-q.x,c.z-q.z)<3)||G.mg&&hypot(G.mg.x-q.x,G.mg.z-q.z)<6)continue;if(fighting('de').some(s=>hypot(s.x-q.ox,s.z-q.oz)<22))continue;q.d=d+R()*14;L.push(q)}
 L.sort((a,b)=>a.d-b.d);for(const q of L.slice(0,n)){const c=civNew(q.x,q.z,q.y,Math.atan2(q.ox-q.x,q.oz-q.z));c.win=q;c.lo=1;c.up=0;c.aT=RR(.4,3)}}
/* and out of the front doors */
function civOut(){const L=[];for(const D of DOORS){if(D.gone||D.lock||D.y>1)continue;const mx=D.hx+D.lx*D.w*.5,mz=D.hz+D.lz*D.w*.5,d=hypot(mx-P.p.x,mz-P.p.z),ox=mx-D.nx*1.3,oz=mz-D.nz*1.3;if(d>46||!inside(ox,oz,1)||!free(ox,oz)||road(ox,oz).d>8)continue;L.push({D,mx,mz,ox,oz,d})}L.sort((a,b)=>a.d-b.d);
 L.slice(0,7).forEach((q,i)=>later(2.4+i*1.1+R()*1.2,()=>{if(G.mode!='play')return;if(!q.D.om&&abs(q.D.th)<.35)q.D.om=4.2;snd('clack',V(q.mx,q.D.Y,q.mz),.6);for(let k=0;k<(i<5?3:2);k++)later(.5+k*.9,()=>{const ix=q.mx+q.D.nx*.9,iz=q.mz+q.D.nz*.9,c=civNew(ix,iz,floorAt(ix,iz,q.D.Y),Math.atan2(-q.D.nx,-q.D.nz));c.exit=[q.ox,q.oz];c.dr=[q.ox,q.oz,ix,iz];if(G.cvK){CIV.splice(CIV.indexOf(c),1);return}c.sp=c.f=='cm'?RR(1.5,2.1):RR(1.7,2.7);if(CIV.filter(o=>o.flag).length<6&&k!=1)civFlag(c)})}));return L.length}
function civWho(c,n){/* whom he or she makes for: you, or one of the others */const U=[{x:P.p.x,z:P.p.z,me:1},...fighting('us').filter(s=>!s.rd&&hypot(s.x-P.p.x,s.z-P.p.z)<34)];return n%3==0?U[0]:U[n%U.length]}
function stepCiv(dt){if(G.ph==3&&!G.surr&&(cvT-=dt)<0){cvT=3;const n=CIV.filter(c=>c.win).length;if(n<5)civPeep(1,42)}
 if(G.shots!==cvS){if(cvS>=0)cvS=G.shots,G.cvQ=G.t;cvS=G.shots}
 CIV.forEach((c,n)=>{c.aT-=dt;
  if(c.win){const q=c.win,hot=!G.surr&&(G.t-(G.cvQ??-9)<3.2||fighting('de').some(s=>hypot(s.x-q.ox,s.z-q.oz)<15));if(hot)c.aT=max(c.aT,RR(1.5,3));const want=!hot&&c.aT<=0;c.lo=clamp(c.lo+(want?-dt*1.3:dt*3.5));c.crT=c.lo>.5?1:0;c.y=q.y-.5*ss(0,1,c.lo);const d=hypot(P.p.x-c.x,P.p.z-c.z);if(want){const fx=q.ox-q.x,fz=q.oz-q.z,px=P.p.x-c.x,pz=P.p.z-c.z;if(px*fx+pz*fz>0)civLook(c,P.p.x,P.p.z,dt);c.pit=clamp(Math.atan2(P.p.y-c.y,d),-.5,.3);if(!c.act||c.aT<-5){c.act=G.surr?cvPick(['wave','cheer','wave','flag']):cvPick(['clasp','wave','']);c.aT=G.surr?-RR(0,2):-RR(0,3)}}else c.act='clasp';c.spd=0;c.vx=c.vz=0;if(!c.lo||c.lo<1||d<60)c.pose(dt);return}
  let go=null;if(c.flee){while(c.path.length&&hypot(c.path[0][0]-c.x,c.path[0][1]-c.z)<.5)c.path.shift();if(c.path[0])go=c.path[0];else if(c.dr){go=[c.dr[2],c.dr[3]];if(hypot(go[0]-c.x,go[1]-c.z)<.5)c.gone=1}c.at={x:c.x+c.vx,z:c.z+c.vz};c.aT=1;c.act='clasp'}else if(c.exit)go=c.exit;else{const w=civWho(c,n),a=n*2.399+.5,r=w.me?2.1+.5*(n%3):1.5+.4*(n%2);if(!c.g||hypot(c.g[2]-w.x,c.g[3]-w.z)>2.2){let[x,z]=snap(w.x+cos(a)*r,w.z+sin(a)*r);c.g=[x,z,w.x,w.z];c.path=G.path(c.x,c.z,x,z).filter(p=>!p[2])}while(c.path.length&&hypot(c.path[0][0]-c.x,c.path[0][1]-c.z)<.4)c.path.shift();if(c.path[0])go=c.path[0];c.at=w}
  if(go){moveTo(c,go[0],go[1],c.sp,dt);if(c.exit&&hypot(go[0]-c.x,go[1]-c.z)<.4)c.exit=null;if(c.spd>.3)civLook(c,c.x+c.vx,c.z+c.vz,dt);if(c.aT<0){c.act=c.flag?'flag':cvPick(['','','wave','cheer']);c.aT=RR(1,3)}}
  else{c.vx*=.8;c.vz*=.8;c.spd=lerp(c.spd,0,.2);civLook(c,c.at.x,c.at.z,dt);if(c.aT<0){const d=hypot(c.at.x-c.x,c.at.z-c.z);c.act=c.flag?cvPick(['flag','flag','cheer']):cvPick(d<2.2?['reach','clasp','wave','cheer']:['wave','cheer','clasp']);c.aT=RR(1.6,4)}c.crT=c.act=='cheer'?.04+.04*sin(G.t*9+n):0}
  for(const o of CIV)if(o!==c&&!o.win){const x=c.x-o.x,z=c.z-o.z,e=hypot(x,z);if(e<.62&&e>.01){c.x+=x/e*(.62-e)*min(1,dt*5);c.z+=z/e*(.62-e)*min(1,dt*5)}}
  c.pose(dt)});
 for(let i=CIV.length-1;i>=0;i--)if(CIV[i].gone){if(CIV[i].flag)scene.remove(CIV[i].flag);CIV.splice(i,1)}
 for(const c of CIV)if(c.flag){const f=c.flag,h=c.j[8],e=c.j[6];f.position.copy(h);t1.copy(h).sub(e).normalize().lerp(V(0,1,0),.45).normalize();f.quaternion.setFromUnitVectors(V(0,1,0),t1);f.fl.rotation.y=c.yaw+PI/2+sin(G.t*5+c.home.x)*.5;f.fl.rotation.z=sin(G.t*7+c.home.z)*.08;f.visible=c.act=='flag'||c.act=='cheer'||c.spd>.3}}
