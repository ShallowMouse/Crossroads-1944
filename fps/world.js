/* ---------- light ---------- */
const scene=new T.Scene(), SUN=V(.58,.42,-.50).normalize();
const sun=new T.DirectionalLight(0xffe2bd,6.4);sun.castShadow=true;scene.add(sun,sun.target);
const sc=sun.shadow;sc.camera.near=1;sc.camera.far=260;sc.bias=-.0004;sc.normalBias=.03;const SBOX=36;Object.assign(sc.camera,{left:-SBOX,right:SBOX,top:SBOX,bottom:-SBOX});
const flashL=new T.PointLight(0xffb45a,0,16,1.6),fireL=new T.PointLight(0xff8a35,30,20,1.7);scene.add(flashL,fireL);
/*QUAD*/
/* ---------- ground shape ---------- */
/* ---------- Carentan: the junction of the Route d'Auvers, the Route de Périers and the Rue de l'Octroi ----------
   Street lines, ground levels, house outlines and heights come from the French national survey (IGN BD TOPO, Licence Ouverte 2.0).
   Metres from the junction: x is east, z is south. Only buildings recorded before 1944, or undated ones on old plots, are stood up. */
const RD=[[[-190,42],[-123.7,26.8],[-105.4,22.7],[-17.3,3.1],[0,-.5]],[[-150,290],[-58.6,115.7],[-27.4,55.1],[0,-.5]],[[0,-.5],[30.4,-54.6],[33.6,-61.3],[45,-80],[56,-102],[68,-125],[92,-172]],[[33.6,-61.3],[22.3,-68.1],[12.5,-74.6]]];
const RH=[[6.3,4.5,3.9,2,0],[8.5,5.4,3.2,0],[0,-1.1,-1.3,-1.9,-2.5,-3,-3.3],[-1.3,-.9,-.1]],RW=[2.75,2.75,2.75,1.9];
const RS=[];RD.forEach((r,k)=>{for(let i=1;i<r.length;i++)RS.push([...r[i-1],...r[i],RH[k][i-1],RH[k][i],k,RW[k]])});
const rq={d:0,h:0,k:0,t:0,s:0};function road(x,z){let b=1e9;for(const q of RS){const ex=q[2]-q[0],ez=q[3]-q[1],l2=ex*ex+ez*ez,t=clamp(((x-q[0])*ex+(z-q[1])*ez)/l2),dx=x-q[0]-ex*t,dz=z-q[1]-ez*t,d=hypot(dx,dz)-q[7];if(d<b){b=d;rq.d=d;rq.h=lerp(q[4],q[5],t);rq.k=q[6];rq.t=t;rq.s=sign(ex*dz-ez*dx)}}return rq}
/* surveyed spot heights away from the streets, relative to 12 m above sea level at the junction */
const SPOT=[[-108,-38,7.7],[-70,-38,5.6],[-31,-36,4.7],[-30,-18,3.2],[-49,-148,3.7],[60,-15,2.6],[52,8,5],[20,25,3.2],[17,70,5.7],[60,60,8],[-18,16,1.3],[-14,10,.4],[13,-1,-.3],[30,-34,-1.2],[12,-40,-1.1],[1,-83,.4],[56,-86,-2],[45,-106,-2.2],[-90,75,6],[-20,110,6],[80,-60,-2.4]];
const TOWN=(x,z)=>ss(-20,-8,x)*ss(26,8,z+x*.3);
const CR=[[-46,8,2.2,.55],[-31,11.5,1.6,.42],[-62,24,2.6,.7],[-5,8.6,1.7,.4],[21,-24,1.6,.35],[36,-59,1.9,.45],[-34,44,2,.5],[-12,-22,2.4,.6],[-78,6,2.8,.7],[2,-52,2,.5],[-49,60,2.6,.65],[25,14,2,.5]];
function H0(x,z){let a=0,w=0;for(const s of SPOT){const k=1/Math.pow((x-s[0])**2+(z-s[1])**2+40,1.7);a+=s[2]*k;w+=k}const r=road(x,z),d=r.d,hr=r.h;{const k=60/Math.pow(d*d+40,1.7);a+=hr*k;w+=k}let y=lerp(a/w,hr,ss(9,1.5,d));const off=ss(.2,3,d),tw=TOWN(x,z);
 y+=(fbm(x*.09+30,z*.09+80,3)-.5)*.45*off*(1-tw*.7);if(d<0)y+=.05*(1-ss(-2.6,0,-abs(d+1.4)-1.2));
 /* shallow ditches on both sides of the country roads */
 if(r.k<2){const q=d-1.55,dt=(1-tw)*ss(15,24,hypot(x,z));y-=.62*exp(-((q/.62)**2))*dt;y+=.16*exp(-(((d-2.9)/.7)**2))*dt}
 for(const c of CR){const e=hypot(x-c[0],z-c[1])/c[2];if(e<1.7)y+=e<1?-c[3]*(1-e*e)+.16*e*e:.16*max(0,1-(e-1)/.7)}
 const out=ss(120,300,hypot(x,z));return y+out*(fbm(x*.008+4,z*.008+4,4)*26-9)}
const HX0=-124,HZ0=-150,HS=.5,HW=432,HD=572,HG=new Float32Array(HW*HD);for(let j=0;j<HD;j++)for(let i=0;i<HW;i++)HG[j*HW+i]=H0(HX0+i*HS,HZ0+j*HS);
const H=(x,z)=>{const u=(x-HX0)/HS,v=(z-HZ0)/HS;if(u<0||v<0||u>=HW-1||v>=HD-1)return H0(x,z);const i=u|0,j=v|0,a=u-i,b=v-j,k=j*HW+i;return(HG[k]*(1-a)+HG[k+1]*a)*(1-b)+(HG[k+HW]*(1-a)+HG[k+HW+1]*a)*b};
const street=(x,z)=>ss(.25,-.35,road(x,z).d);
const XB=[-106,84],ZB=[-122,120],inside=(x,z,m=0)=>x>XB[0]+m&&x<XB[1]-m&&z>ZB[0]+m&&z<ZB[1]-m;
/* the same ground height for the shaders, so damp and dirt climb walls from the real foot of each wall */
const hTx=new T.DataTexture(HG,HW,HD,T.RedFormat,T.FloatType);hTx.minFilter=hTx.magFilter=T.LinearFilter;hTx.needsUpdate=true;const uH={value:hTx};if(VISB)for(const l of[T.ShaderLib.physical,T.ShaderLib.standard])l.uniforms.visH={value:hTx};const GY=`uniform highp sampler2D hT;float gY(vec2 p){return texture2D(hT,(p-vec2(${HX0.toFixed(1)},${HZ0.toFixed(1)}))/vec2(${(HW*HS).toFixed(1)},${(HD*HS).toFixed(1)})).r;}\n`;
/* ---------- solids ---------- */
const HOOK={},boxes=[],grid=new Map(),CELL=4,gk=(i,j)=>(i+200)*500+j+200;let stamp=0;
function reg(b){b.dead=false;const R=hypot(b.hx,b.hz);b.cells=[];for(let i=floor((b.x-R)/CELL);i<=floor((b.x+R)/CELL);i++)for(let j=floor((b.z-R)/CELL);j<=floor((b.z+R)/CELL);j++){const k=gk(i,j);let a=grid.get(k);if(!a)grid.set(k,a=[]);a.push(b);b.cells.push(a)}boxes.push(b);navBox(b,1);HOOK.add?.(b);return b}
function unreg(b){if(b.dead)return;b.dead=true;for(const a of b.cells)a.splice(a.indexOf(b),1);boxes.splice(boxes.indexOf(b),1);navBox(b,-1);HOOK.del?.(b)}
/* half-metre walk map for the soldiers */
const NX=400,NZ=500,X0=-112,Z0=-126,nav=new Uint8Array(NX*NZ);
const ni=x=>floor((x-X0)*2),nj=z=>floor((z-Z0)*2),free=(x,z)=>{const i=ni(x),j=nj(z);return i>1&&j>1&&i<NX-2&&j<NZ-2&&!nav[j*NX+i]};
function navBox(b,d){if(b.nonav)return;const g=H(b.x,b.z);if(b.y+b.hy<g+.5||b.y-b.hy>g+1.6)return;const R=hypot(b.hx,b.hz)+.4;for(let j=max(0,nj(b.z-R));j<=min(NZ-1,nj(b.z+R));j++)for(let i=max(0,ni(b.x-R));i<=min(NX-1,ni(b.x+R));i++){const dx=X0+i/2+.25-b.x,dz=Z0+j/2+.25-b.z,lx=dx*b.c-dz*b.s,lz=dx*b.s+dz*b.c;if(abs(lx)<b.hx+.3&&abs(lz)<b.hz+.3)nav[j*NX+i]+=d}}
const RES={t:0,b:null,n:V()};
function cast(ox,oy,oz,dx,dy,dz,mx,skip){stamp++;let best=mx,hb=null,nx=0,ny=0,nz=0;let i=floor(ox/CELL),j=floor(oz/CELL);const si=dx>0?1:-1,sj=dz>0?1:-1,di=abs(CELL/(dx||1e-9)),dj=abs(CELL/(dz||1e-9));let ti=((dx>0?i+1:i)*CELL-ox)/(dx||1e-9),tj=((dz>0?j+1:j)*CELL-oz)/(dz||1e-9),t0=0;
 for(let q=0;q<130&&t0<best;q++){const a=grid.get(gk(i,j));if(a)for(const b of a){if(b.st===stamp||b===skip)continue;b.st=stamp;const px=ox-b.x,py=oy-b.y,pz=oz-b.z,lx=px*b.c-pz*b.s,lz=px*b.s+pz*b.c,ex=dx*b.c-dz*b.s,ez=dx*b.s+dz*b.c;let lo=0,hi=best,ax=-1,sg=0;
   const slab=(p,d,h,k)=>{if(abs(d)<1e-8)return abs(p)<h;let a=(-h-p)/d,c=(h-p)/d,s=-1;if(a>c){const t=a;a=c;c=t;s=1}if(a>lo){lo=a;ax=k;sg=s}if(c<hi)hi=c;return lo<=hi};
   if(slab(lx,ex,b.hx,0)&&slab(py,dy,b.hy,1)&&slab(lz,ez,b.hz,2)&&lo<best&&ax>=0){best=lo;hb=b;if(ax==1){nx=0;ny=sg;nz=0}else if(ax==0){nx=sg*b.c;ny=0;nz=-sg*b.s}else{nx=sg*b.s;ny=0;nz=sg*b.c}}}
  if(ti<tj){t0=ti;ti+=di;i+=si}else{t0=tj;tj+=dj;j+=sj}}
 RES.t=best;RES.b=hb;RES.n.set(nx,ny,nz);return hb}
function castAll(o,d,mx){cast(o.x,o.y,o.z,d.x,d.y,d.z,mx);if(d.y<.05)for(let t=.5;t<RES.t;t+=.8){const x=o.x+d.x*t,y=o.y+d.y*t,z=o.z+d.z*t;if(y<H(x,z)){RES.t=t;RES.b='ground';RES.n.set(0,1,0);break}}return RES.b}
const clear=(ax,ay,az,bx_,by,bz)=>{const dx=bx_-ax,dy=by-ay,dz=bz-az,l=hypot(dx,dy,dz)||1;if(cast(ax,ay,az,dx/l,dy/l,dz/l,l-.05))return false;if(l>3)for(let t=1;t<l-.6;t+=1.1){const k=t/l;if(ay+dy*k<H(ax+dx*k,az+dz*k)-.04)return false}return true};
/* highest surface a foot at height y can stand on */
function floorAt(x,z,y,r=.12){let h=H(x,z);const a=grid.get(gk(floor(x/CELL),floor(z/CELL)));if(a)for(const b of a){const t=b.y+b.hy;if(t<=h||t>y+.5)continue;const px=x-b.x,pz=z-b.z;if(abs(px*b.c-pz*b.s)<b.hx+r&&abs(px*b.s+pz*b.c)<b.hz+r)h=t}return h}
function pushOut(p,r,h,vel){for(let q=0;q<2;q++)for(let i=-1;i<2;i++)for(let j=-1;j<2;j++){const a=grid.get(gk(floor(p.x/CELL)+i,floor(p.z/CELL)+j));if(a)for(const b of a){if(b.y+b.hy<=p.y+.46||b.y-b.hy>=p.y+h)continue;const px=p.x-b.x,pz=p.z-b.z,lx=px*b.c-pz*b.s,lz=px*b.s+pz*b.c,cx=clamp(lx,-b.hx,b.hx),cz=clamp(lz,-b.hz,b.hz);let ex=lx-cx,ez=lz-cz,d=hypot(ex,ez);if(d>=r)continue;if(d<1e-4){if(b.hx-abs(lx)<b.hz-abs(lz)){ex=sign(lx)||1;ez=0;d=-(b.hx-abs(lx))}else{ex=0;ez=sign(lz)||1;d=-(b.hz-abs(lz))}}else{ex/=d;ez/=d}const k=r-d,wx=ex*b.c+ez*b.s,wz=-ex*b.s+ez*b.c;p.x+=wx*k;p.z+=wz*k;if(vel){const n=vel.x*wx+vel.z*wz;if(n<0){vel.x-=n*wx;vel.z-=n*wz}}}}}

/* ---------- materials: box-projected in metres so every wall block lines up ---------- */
const uN={value:noiseT},uT={value:0},uFr={value:0},uF={value:[[16.8,7.6,-48.8,1.2],[-21.4,6.2,23.4,1.1],[12.2,4.4,-2.6,.55],[-51.6,4.2,33,.6],[56,4.6,-84,.6]].map(a=>new T.Vector4(...a))};
const BUMP=`vec3 bmpN(vec3 N,float h){vec3 sX=dFdx(-vViewPosition),sY=dFdy(-vViewPosition),R1=cross(sY,N),R2=cross(N,sX);float d=dot(sX,R1);return normalize(abs(d)*N-sign(d)*(clamp(dFdx(h),-.02,.02)*R1+clamp(dFdy(h),-.02,.02)*R2));}
vec2 pom(sampler2D t,vec2 uv,vec3 P,float depth,float mxd){vec3 V=P-cameraPosition;float ds=length(V);if(ds>mxd)return uv;V/=ds;vec3 a=dFdx(P),b=dFdy(P);vec2 c=dFdx(uv),d=dFdy(uv);vec3 N=normalize(cross(a,b));if(dot(N,V)>0.)N=-N;float D=c.x*d.y-c.y*d.x;if(abs(D)<1e-12)return uv;vec3 Tn=(a*d.y-b*c.y)/D,Bn=(b*c.x-a*d.x)/D;float vn=-dot(V,N);vec3 s=(V+N*vn)/max(vn,.18);vec2 st=vec2(dot(s,Tn)/dot(Tn,Tn),dot(s,Bn)/dot(Bn,Bn))*depth*smoothstep(mxd,mxd*.6,ds);
float n=14.,h=1.,q=0.,ph=1.;vec2 u=uv;for(int i=0;i<14;i++){q=textureGrad(t,u,c,d).a;if(q>=h)break;ph=q-h;h-=1./n;u+=st/n;}float e=q-h;return u-st/n*(e/max(e-ph,1e-4));}
`;
function bm(map,nor,k,o={},frag='',rel=0){const m=std({map,normalMap:nor,roughness:.9,...o});m.onBeforeCompile=sh=>{sh.uniforms.nt=uN;sh.uniforms.brick={value:brickT};sh.uniforms.uF=uF;sh.uniforms.hT=uH;sh.vertexShader='varying vec3 vW;\n'+sh.vertexShader.replace('#include <uv_vertex>',`#include <uv_vertex>
#ifdef USE_INSTANCING
{vec3 s=vec3(length(instanceMatrix[0].xyz),length(instanceMatrix[1].xyz),length(instanceMatrix[2].xyz)),q=position*s,a=abs(normal),w=instanceMatrix[3].xyz;vec3 X=instanceMatrix[0].xyz/s.x,Z=instanceMatrix[2].xyz/s.z;float ox=dot(w,X),oz=dot(w,Z);
vec2 t=a.x>.6?vec2(q.z+oz,q.y+w.y):a.y>.6?vec2(q.x+ox,q.z+oz):vec2(q.x+ox,q.y+w.y);vMapUv=t*${k.toFixed(3)};vNormalMapUv=vMapUv;}
#endif`).replace('#include <project_vertex>',`#include <project_vertex>
{vec4 q=vec4(transformed,1.);
#ifdef USE_INSTANCING
q=instanceMatrix*q;
#endif
vW=(modelMatrix*q).xyz;}`);sh.fragmentShader=GY+'varying vec3 vW;uniform sampler2D nt,brick;uniform vec4 uF[5];float peel=0.;\n'+sh.fragmentShader.replace('void main() {',BUMP+'void main() {').replace('#include <map_fragment>',rel?'vec2 pUv=pom(normalMap,vMapUv,vW,'+rel+',11.);\n#define vMapUv pUv\n#include <map_fragment>\n#undef vMapUv':'#include <map_fragment>').replace('#include <normal_fragment_maps>',(rel?'#define vNormalMapUv pUv\n#include <normal_fragment_maps>\n#undef vNormalMapUv':'#include <normal_fragment_maps>')+(frag&&frag.includes('peel')?'\nnormal=bmpN(normal,peel);':'')).replace('#include <color_fragment>','#include <color_fragment>\n'+frag+`\nfor(int i=0;i<5;i++){vec3 q=vW-uF[i].xyz;float up=smoothstep(-.6,.5,q.y)*smoothstep(4.6,.3,q.y),wd=length(q.xz);float s=up*smoothstep(4.6+uF[i].w,2.6,wd+(texture2D(nt,vW.xz*.12+vW.y*.07).r-.5)*3.);diffuseColor.rgb*=1.-.86*s*clamp(uF[i].w,0.,1.);}
`+'{float gh=vW.y-gY(vW.xz),dn=texture2D(nt,vW.xz*.2+vW.y*.1).r-.5;diffuseColor.rgb=mix(diffuseColor.rgb*vec3(.50,.47,.40),diffuseColor.rgb,smoothstep(-.1,1.0,gh+dn*1.4));float ms=smoothstep(.55,.0,gh+dn*.9)*smoothstep(.45,.62,texture2D(nt,vW.xz*.7+vW.y*.5).g);diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.085,.105,.045),ms*.55);}')};m.customProgramCacheKey=()=>k+frag+rel;return m}
const brickT=TXS.brick.c,stoneT=TXS.rubble.c,stoneN=TXS.rubble.n,woodT=TXS.wood.c,woodN=TXS.wood.n;const TX=touch?512:1024;
const metT=dataTex(256,(u,v)=>{const n=fbm(u*8,v*8,5,8),r=ss(.5,.62,n);return[lerp(.30,.40,r),lerp(.31,.24,r),lerp(.28,.15,r)]},true),metN=normTex(256,(u,v)=>fbm(u*14,v*14,4,14),1.4);
const clN=normTex(256,(u,v)=>.35*sin(u*2*PI*64)*sin(v*2*PI*64)+1.9*fbm(u*5,v*3,4,0),2.2);
const bagT=dataTex(256,(u,v)=>{const w=.5+.5*sin(u*2*PI*40)*sin(v*2*PI*40),k=.44+w*.10+(fbm(u*5,v*5,4,5)-.5)*.32;return[k*1.08,k*.96,k*.72]},true);
const PEEL=`{float gK=vW.y-gY(vW.xz);vec4 a=texture2D(nt,vW.xy*.055+vW.zz*.055),b=texture2D(nt,vW.zy*.21+vW.xx*.21);float p=smoothstep(.615,.635,a.r*.75+b.g*.25+(1.-smoothstep(.2,1.9,gK))*.10);
float ed=smoothstep(.59,.615,a.r*.75+b.g*.25+(1.-smoothstep(.2,1.9,gK))*.10)*(1.-p);diffuseColor.rgb=mix(diffuseColor.rgb*(1.-.35*ed),texture2D(brick,vMapUv*1.5625).rgb*(.75+.5*b.g),p);float lb=dot(texture2D(brick,vMapUv*1.5625).rgb,vec3(.33));peel=mix(.035+.012*texture2D(nt,vW.xy*.9+vW.zz*.9).r,smoothstep(.30,.42,1.-lb)*.012,p);
float ck=abs(texture2D(nt,vW.xy*.16+vW.zz*.16).b-.5)+.35*abs(texture2D(nt,vW.xy*.9+vW.zz*.9).a-.5);float cr=smoothstep(.035,.012,ck)*smoothstep(.45,.6,a.g)*(1.-p);diffuseColor.rgb*=1.-.55*cr;peel-=.008*cr;
float st=texture2D(nt,vec2((vW.x+vW.z)*.45,vW.y*.02)).g;diffuseColor.rgb*=.80+.36*st;}`;
const tx=(n,k,o,frag,rel)=>bm(TXS[n].c,TXS[n].n,1/k,o,frag,rel);
const MAT={plaster:tx('render',3,{},PEEL),stone:tx('rubble',2.9,{},'',.040),stone2:tx('rubble2',2.7,{},'',.035),brick:tx('brick',1.92,{},'',.016),wood:tx('wood',1.2),paint:tx('wood',1.2,{},'diffuseColor.rgb=vec3(dot(diffuseColor.rgb,vec3(.6)))*vColor*2.;'),metal:bm(metT,metN,.6,{metalness:.55,roughness:.62}),tile:tx('slate',1.6),lime:tx('render',2.2,{},'{float gK=vW.y-gY(vW.xz);{float l=dot(diffuseColor.rgb,vec3(.33))/.42;vec4 b=texture2D(nt,vW.xy*.11+vW.zz*.13);diffuseColor.rgb=vColor*mix(.80,.92,clamp(l,.0,1.4))*(.86+.24*b.g);diffuseColor.rgb*=mix(vec3(1.),vec3(.86,.78,.62),smoothstep(.56,.74,b.r)*.6);}float dm=smoothstep(.75,.0,gK)*texture2D(nt,vW.xz*.6+vW.y*.4).r;diffuseColor.rgb*=1.-.45*dm;}'),flag:tx('ashlar',2.4,{},'diffuseColor.rgb*=vec3(1.02,.95,.85)*(.78+.44*texture2D(nt,vW.xz*.7).g);')};
/* furniture: real size of each piece, width height depth; T = oak and walnut, the rest is painted, iron, cloth or stone */
const FD={table:[1.8,.76,.8],bench:[1.6,.45,.28],chair:[.44,.92,.5],buffet:[1.44,2.1,.52],armoire:[1.55,2.12,.62],bed:[1.12,1.16,2.04],wash:[.78,1.04,.46],clock:[.48,2.1,.3],hearth:[1.7,2.69,.9],stove:[.92,2.45,.64],tset:[.8,.286,.4],lamp:[.36,.66,.36],cross:[.17,.3,.04],frame:[.42,.52,.03],shelf:[1.6,1.32,.22],bar:[2.5,1.48,.74],gtable:[.61,.74,.61],sack:[.52,.74,.4],curt:[.72,1.53,.06],rug:[1.5,.02,.9],sink:[.95,.98,.52],bal:[.05,.9,.05],post:[.11,1.12,.11]};
const PIECE=['win','shut','door','gut','pipe','chim','quoin','sill','ash','kerb','crate',...Object.keys(FD)],townM=rigid({ws:3}),ASM='.42,.39,.32',stM=rigid({ws:3,scan:{t:'ashlar',k:1.6,m:ASM,a:.95,d:.010}}),wdM=rigid({ws:3,scan:{t:'wood',k:.9,m:'.21,.18,.145',a:.75,d:.0022,local:1}}),slM=rigid({ws:3,scan:{t:'road',k:1.7,m:'.17,.158,.135',a:.55,d:.003}});for(const k of PIECE)MAT[k]=['quoin','sill','ash','kerb'].includes(k)?stM:['shut','door','crate'].includes(k)?wdM:k=='chim'?slM:townM;
const LIST={};for(const k in MAT)LIST[k]=[];
/* one block: drawn as an instance, solid to bullets and boots */
function bx(m,x,y,z,w,h,d,o={}){const f=o.f,a=(f?f.a:0)+(o.a||0);if(f){const c=cos(f.a),s=sin(f.a);[x,z]=[f.x+x*c+z*s,f.z-x*s+z*c];y+=f.y||0}const i=LIST[m].length;LIST[m].push({x,y,z,w,h,d,a,rx:o.rx||0,rz:o.rz||0,c:o.c||'#ffffff'});
 if(o.ghost)return null;return reg({x,y,z,hx:w/2,hy:h/2,hz:d/2,c:cos(a),s:sin(a),m,i,hp:o.hp||0,col:o.c})}
/* ---------- walls, windows and houses ---------- */
const WINS=[],O_=o=>o.out||1;
function wall(f,m,ax,x,z,len,y0,h,t,op,o={}){
 const put=(c,w,y,hh,ex={})=>{if(w<.05||hh<.05)return;const b=ax?bx(m,x,y+hh/2,z+c,t,hh,w,{f,...o,...ex}):bx(m,x+c,y+hh/2,z,w,hh,t,{f,...o,...ex});if(o.lin&&!o.ruin&&b){const e=-(o.out||1)*(t/2-.006);ax?bx('lime',x+e,y+hh/2,z+c,.02,hh,w+.002,{f,c:o.lin,ghost:true}):bx('lime',x+c,y+hh/2,z+e,w+.002,hh,.02,{f,c:o.lin,ghost:true});b.ln=[['lime',LIST.lime.length-1]];b.lc=o.lin;b.lo=-(o.out||1)}if(b)b.la=!!ax};
 op=[...op].sort((a,b)=>a.c-b.c);let s=-len/2;const jag=c=>o.ruin?h*clamp(.35+fbm((x+c)*.55+f.x+300,(z+c)*.4+y0+f.z+300,2)*1.15-o.ruin*.62,.12,1):h;
 const solid=(a,b)=>{const n=max(1,Math.round((b-a)/(o.ruin?.8:1.9)));for(let i=0;i<n;i++){const w=(b-a)/n,c=a+w*(i+.5);put(c,w,y0,jag(c),{hp:120})}};
 /* ornament: q runs along the wall, e outwards */
 const G_=(k,q,y,e,w,hh,d,c,ex={})=>{const lx=ax?x+e:x+q,lz=ax?z+q:z+e;return bx(k,lx,y,lz,w,hh,d,{f,c,ghost:true,a:(ax?(o.out>0?PI/2:-PI/2):(o.out>0?0:PI))+(ex.a||0),...ex.o})},O=(o.out||1);
 for(const p of op){let wn_=null;if(p.y0>0&&o.hi!==undefined&&!o.ruin){wn_={h:o.hi,k:o.k,c:p.c,ax,lx:ax?x:x+p.c,lz:ax?z+p.c:z,out:O_(o),y0:p.y0,y1:p.y1,w:p.w,shut:false,g:-1};WINS.push(wn_)}solid(s,p.c-p.w/2);const hh=jag(p.c);if(p.y0>0)put(p.c,p.w,y0,min(p.y0,hh),{hp:90});if(hh>p.y1+.15)put(p.c,p.w,y0+p.y1,hh-p.y1,{hp:120});
  if(hh>p.y1){const yt=y0+p.y1,yb=y0+p.y0,e=O*(t/2),st=o.dress||'#d9cdb2';G_('ash',p.c,yt+.13,e,p.w+.46,.26,.12,st);
   if(p.y0>0){G_('sill',p.c,yb-.045,e+O*.03,p.w+.24,.09,.26,st);for(const q of[-1,1])for(let k=0;k<4;k++)G_('ash',p.c+q*(p.w/2+(k%2?.09:.14)),yb+(k+.5)*(yt-yb)/4,e-O*.045,k%2?.18:.28,(yt-yb)/4-.012,.12,st);
    if(!o.nowin){const col=o.trim||'#cfc9b8';G_('win',p.c,(yt+yb)/2,-O*.02,p.w,yt-yb,.14,col);if(!p.open&&!o.ruin&&R()<.74){const c=cos(f.a),s_=sin(f.a),lx=ax?x-O*.012:x+p.c,lz=ax?z+p.c:z-O*.012;if(wn_)wn_.g=glass.length;glass.push({x:f.x+lx*c+lz*s_,y:(yt+yb)/2+(f.y||0),z:f.z-lx*s_+lz*c,w:p.w-.14,h:yt-yb-.14,a:f.a+(ax?PI/2:0)})}
     for(const q of[-1,1])if(R()<.86){const dr=R()<.12?1:0,cw=p.w*.51;if(R()<.16&&!p.open&&(wn_&&(wn_.shut=true),1))G_('shut',p.c+q*p.w*.25,(yb+yt)/2,e-O*.05,cw,yt-yb,.05,o.shut);else G_('shut',p.c+q*(p.w*.76+.03),(yb+yt)/2-dr*.10,e+O*.045,cw,yt-yb,.05,o.shut,{a:q*O*RR(.02,.12),o:dr?{rz:q*.10}:{}})}}}
   else{for(const q of[-1,1])for(let k=0;k<5;k++)G_('ash',p.c+q*(p.w/2+(k%2?.09:.15)),yb+(k+.5)*(yt-yb)/5,e-O*.045,k%2?.18:.30,(yt-yb)/5-.012,.12,st);G_('ash',p.c,yb+.03,e+O*.10,p.w+.3,.14,.5,st);
    if(!o.nodoor&&R()<.85){const w=p.w*.94,ag=RR(1.35,1.9)*(R()<.5?1:-1),q=sign(ag);G_('door',p.c+q*(p.w/2-.03)*1-q*.02,(yt+yb)/2,-O*(t/2+w/2-.04),w,yt-yb-.04,.12,o.dcol||'#6d5a44',{a:PI/2*q+RR(-.12,.12)})}}}
  s=p.c+p.w/2}solid(s,len/2)}
const glass=[],roofs=[],gables=[],rock=[],bagsL=[],beams=[],HOUSES=[];
/* ---------- the inside of a house ----------
   The street door opens into a passage with the stairs; kitchen and best room lie to either side, bedrooms above, the loft on top. */
let qs=77123;const Q_=()=>{qs=(qs*1664525+1013904223)>>>0;return qs/4294967296},QR=(a,b)=>a+Q_()*(b-a),qp=a=>a[floor(Q_()*a.length)];
const LIME=['#e9e2d0','#dfe3dc','#e6d6b4','#cfd8d6','#e4d9cd','#d9cfae'];
/* houses with a vaulted cellar; its hatch is in the kitchen floor. Townspeople sat out the fighting in cellars like these until 12 June. */
const VAULT=new Set([1,2,4,10,20]),HATCH=[];
function planRooms(h){const{w,d,fl,o}=h,t=.46,W=w/2-t,D=d/2-t,dr=o.doors||'';if(o.ruin||w<4.9||d<4.8||!/[ce]/.test(dr))return;const nz=max(1,Math.round(d/(o.bay||3.1))),i=floor(nz/2),dc=(i+.5)/nz*d-d/2;
 let a=max(-D,dc-.85),b=min(D,dc+1.55);if(a+D<1.7)a=-D;if(D-b<1.7)b=D;h.rooms=[];if(a>-D)h.rooms.push({z0:-D,z1:a-.05,q:-1});if(b<D)h.rooms.push({z0:b+.05,z1:D,q:1});h.hall={z0:a,z1:b};h.dc=dc;h.W=W;h.D=D;
 if(fl>1){const n=Math.ceil((h.h-.07)/.232),run=min((n-1)*.245,2*W-1.75),x0=min(W-.95,run/2+.55),z1=b-.02,z0=z1-.92;h.st={n,x0,x1:x0-run,z0,z1,zc:(z0+z1)/2,zp:max(a+.38,z0-.55)}}
 h.dx=[h.st?max(-W+.62,h.st.x1-.75):0,0]}
function furnish(h){if(!h.rooms){if(h.fl==1&&!h.o.ruin&&h.w>4.5)barn(h);return}const{f,w,d,fl,W,D,st,hall,o}=h;const T_=.10;
 for(let k=0;k<fl;k++){const y=k*h.h,top=h.h-(k<fl-1?.16:0),c=LIME[(h.hi*3+k*5+2)%LIME.length],attic=o.attic&&k==fl-1;
  /* partitions with a doorway into each room */
  for(const r of h.rooms){const z=r.q<0?r.z1+.05:r.z0-.05,dx=r.q>0?h.dx[0]:h.dx[1],pw=1.0;r.door=[dx,z];const seg=(a,b,y0,y1)=>{const n=max(1,Math.round((b-a)/1.3));for(let i=0;i<n;i++){const e=(b-a)/n;if(e>.04)bx('lime',a+e*(i+.5),y+(y0+y1)/2,z,e,y1-y0,T_,{f,c,hp:70})}};seg(-W,dx-pw/2,0,top);seg(dx+pw/2,W,0,top);seg(dx-pw/2,dx+pw/2,2.06,top);
   for(const s of[-1,1])bx('wood',dx+s*(pw/2+.03),y+1.05,z,.08,2.1,T_+.05,{f,ghost:true,c:'#7d654a'});bx('wood',dx,y+2.1,z,pw+.2,.09,T_+.05,{f,ghost:true,c:'#7d654a'})}
  if(st&&k<fl-1)stairs(h,k);
  const S=[{z0:hall.z0,z1:hall.z1,hall:1},...h.rooms];for(const r of S)fitOut(h,k,r,r.hall?(k?'landing':'hall'):attic?'loft':k?'bed':r.q==(o.chim||[1])[0]||h.rooms.length==1?(o.cafe?'cafe':'kitchen'):o.cafe?'cafe':'parlour')}}
function stairs(h,k){const{f,st}=h,y=k*h.h,n=st.n,run=st.x0-st.x1,tr=run/(n-1),wd=st.z1-st.z0,zc=st.zc,c='#8a7355';const rise=(h.h-.07*(k?0:1))/n,b0=k?0:.07;
 for(let i=1;i<n;i++){const x=st.x0-(i-.5)*tr,t=y+b0+rise*i;bx('wood',x,t-.02,zc,tr+.03,.04,wd,{f,c});const s=bx('wood',x+tr/2-.01,t-rise/2-.02,zc,.02,rise,wd,{f,ghost:true,c:'#7b6549'})}
 const L=hypot(run,h.h),a=Math.atan2(h.h,run),mx=(st.x0+st.x1)/2;for(const z of[st.z0+.015,st.z1-.015])bx('wood',mx,y+h.h/2-.12,z,L+.1,.24,.035,{f,rz:-a,ghost:true,c:'#6f5a40'});
 /* banister up the open side, and a rail round the well on the floor above */
 bx('wood',mx,y+h.h/2+.90,st.z0+.03,L,.05,.06,{f,rz:-a,ghost:true,c:'#6a5238'});for(let i=1;i<n;i+=1){const x=st.x0-(i-.5)*tr;bx('bal',x,y+b0+rise*i+.43,st.z0+.03,.05,.88,.05,{f,ghost:true})}bx('post',st.x0+.05,y+.62,st.z0+.03,.11,1.12,.11,{f,ghost:true});
 const Y=y+h.h,rail=(x0,z0,x1,z1)=>{const X=abs(x1-x0)>abs(z1-z0),l=X?abs(x1-x0):abs(z1-z0),n=Math.round(l/.17),b=bx('wood',(x0+x1)/2,Y+.92,(z0+z1)/2,X?l:.06,.05,X?.06:l,{f,c:'#6a5238',hp:45});b.y=f.y+Y+.47;b.hy=.47;b.ln=[];for(let i=0;i<n;i++){const t=(i+.5)/n;bx('bal',lerp(x0,x1,t),Y+.45,lerp(z0,z1,t),.05,.88,.05,{f,ghost:true});b.ln.push(['bal',LIST.bal.length-1])}};
 rail(st.x1+.05,st.z0-.02,st.x0+.04,st.z0-.02);if(k+2>=h.fl)rail(st.x0+.04,st.z0,st.x0+.04,st.z1);for(const x of[st.x0+.04])bx('post',x,Y+.52,st.z0-.02,.11,1.12,.11,{f,ghost:true})}
/* pieces are set against the walls where doors, windows, hearth and stairs leave room for them */
function fitOut(h,k,r,kind){const{f,W,o,st}=h,y=k*h.h+(k?0:.07),t=.46,used=[],D=h.D,wins=WINS.filter(q=>q.h==h.hi&&q.k==k);
 const box=(x,z,w,d,m=0)=>[x-w/2-m,x+w/2+m,z-d/2-m,z+d/2+m],hit=(a,b)=>a[0]<b[1]&&a[1]>b[0]&&a[2]<b[3]&&a[3]>b[2],free_=b=>b[0]>=-W-.01&&b[1]<=W+.01&&b[2]>=r.z0-.01&&b[3]<=r.z1+.01&&!used.some(u=>hit(b,u));
 /* keep doorways and firing room at the windows clear */
 if(k==0){for(const s of[-1,1])if((o.doors||'').includes(s<0?'c':'e'))used.push(box(s*(W-.55),h.dc,1.3,1.5));if((o.doors||'').includes('a')&&r.q==-1)used.push(box(0,-D+.6,1.5,1.4))}
 for(const q of h.rooms){const s=r.hall?-q.q:q.q;if(r===q||r.hall)used.push(box(q.door[0],q.door[1]+(r.hall?-q.q*.6:q.q*.6),1.1,1.2))}
 if(r.hall&&st){used.push([st.x1-.95,st.x0+.95,st.z0-.75,st.z1])}
 const hi=wins.map(q=>({x:q.lx,z:q.lz,ax:q.ax,s:sign(q.ax?q.lx:q.lz)})).filter(q=>q.ax?q.z>r.z0-.3&&q.z<r.z1+.3:(q.s<0?r.q==-1||r.z0<=-D+.1:r.q==1||r.z1>=D-.1));if(k)for(const q of hi)used.push(q.ax?box(q.s*(W-.5),q.z,1.0,.9):box(q.x,q.s*(D-.5),.9,1.0));
 if(!k&&VAULT.has(h.hi)&&(kind=='kitchen'||kind=='cafe')&&!HATCH.some(q=>q.h==h)){const cx=W-.62,cz=(r.z0+r.z1)/2,c='#c2a880';used.push(box(cx,cz,1.0,1.1));for(let i=0;i<5;i++)bx('wood',cx,y+.022,cz-.4+i*.2,.86,.045,.19,{f,ghost:true,c:i%2?c:'#ad9470'});for(const s of[-1,1]){bx('wood',cx+s*.30,y+.052,cz,.10,.02,.98,{f,ghost:true,c:'#94795a'});bx('stone2',cx+s*.50,y+.012,cz,.12,.05,1.2,{f,ghost:true});bx('stone2',cx,y+.012,cz+s*.56,1.0,.05,.12,{f,ghost:true})}bx('metal',cx-.25,y+.066,cz,.05,.02,.16,{f,ghost:true,c:'#2c2a28'});HATCH.push({h,x:f.x+cx*cos(f.a)+cz*sin(f.a),z:f.z-cx*sin(f.a)+cz*cos(f.a),y:f.y+y})}
 const put=(n,x,z,a,yy=0,g={})=>{const[w,H_,d]=FD[n],s=g.s||1;bx(n,x,y+yy+H_*s/2,z,w*s,H_*(g.sy||s),d*s,{f,a,ghost:true,c:g.c});const i=LIST[n].length-1;if(g.on){g.on.ln.push([n,i]);return null}if(g.ghost)return null;const q=bx('wood',x,y+yy+H_/2,z,.001,.001,.001,{f,ghost:true}),X=f.x+x*cos(f.a)+z*sin(f.a),Z=f.z-x*sin(f.a)+z*cos(f.a);LIST.wood.pop();return reg({x:X,y:f.y+y+yy+(g.hh||H_)/2,z:Z,hx:w*(g.hw||.94)/2,hy:(g.hh||H_)/2,hz:d*.92/2,c:cos(f.a+a),s:sin(f.a+a),m:g.m||'wood',i:-1,ln:[[n,i]],hp:g.m?0:g.hp||90})};
 /* walls: 0 = gable at -z, 1 = gable at +z, 2 = c side, 3 = e side; the partition side counts as a wall too */
 const wall_=(n,opt={})=>{const[w,H_,d]=FD[n],tall=H_>.95&&!opt.low;const L=[];for(const s of opt.sides||[0,1,2,3]){const along=s<2?2*W:r.z1-r.z0,m=w/2+.04;for(let c=-along/2+m;c<=along/2-m+1e-6;c+=.12){let x,z,a;if(s<2){x=c;z=s?r.z1-d/2-.03:r.z0+d/2+.03;a=s?PI:0}else{z=(r.z0+r.z1)/2+c;x=s==2?-W+d/2+.03:W-d/2-.03;a=s==2?PI/2:-PI/2}
   const b=s<2?box(x,z,w,d,.02):box(x,z,d,w,.02);if(!free_(b))continue;if(tall&&hi.some(q=>q.ax?(s==(q.s<0?2:3))&&abs(q.z-z)<w/2+.55:(s==(q.s<0?0:1))&&abs(q.x-x)<w/2+.55))continue;L.push([opt.mid?abs(c):Q_(),x,z,a,b])}}if(!L.length)return null;L.sort((a,b)=>a[0]-b[0]);const[,x,z,a,b]=L[0];used.push([b[0]-.05,b[1]+.05,b[2]-.05,b[3]+.05]);return{b:put(n,x,z,a,opt.y||0,opt),x,z,a}};
 const deco=(n,yy,cnt=1)=>{for(let i=0;i<cnt;i++){for(let t_=0;t_<14;t_++){const s=floor(Q_()*4),along=s<2?2*W:r.z1-r.z0,c=QR(-along/2+.4,along/2-.4),d=FD[n][2]/2+.008;let x,z,a;if(s<2){x=c;z=s?r.z1-d:r.z0+d;a=s?PI:0}else{z=(r.z0+r.z1)/2+c;x=s==2?-W+d:W-d;a=s==2?PI/2:-PI/2}if(hi.some(q=>q.ax?s>1&&abs(q.z-z)<.85:s<2&&abs(q.x-x)<.85)||h.rooms.some(q=>abs(q.door[1]-z)<.3&&abs(q.door[0]-x)<.8))continue;const b=s<2?box(x,z,FD[n][0],.3):box(x,z,.3,FD[n][0]);if(used.some(u=>u.tall&&hit(u,b)))continue;put(n,x,z,a,yy,{ghost:1});break}}};
 const mid=(n,a,tries=40)=>{const[w,,d]=FD[n];let best=null;for(let i=0;i<tries;i++){const x=QR(-W*.45,W*.45),z=lerp(r.z0,r.z1,QR(.35,.65)),e=abs(cos(a))>.5,b=e?box(x,z,w,d,.35):box(x,z,d,w,.35);if(!free_(b))continue;const q=abs(x)+abs(z-(r.z0+r.z1)/2);if(!best||q<best[0])best=[q,x,z,b]}if(!best)return null;return best};
 const lamp_=()=>put('lamp',QR(-.2,.2),(r.z0+r.z1)/2,0,h.h-(k<h.fl-1?.17:.1)-.68-(k?0:.07),{ghost:1});
 const chairs=(x,z,w,d,n,a0=0)=>{for(let i=0;i<n;i++){const s=i%2?1:-1,ox=(floor(i/2)-.5*(n>2?1:0))*.62+QR(-.06,.06),oz=s*(d/2+.20+Q_()*.18),c=cos(a0),q=sin(a0),X=x+ox*c+oz*q,Z=z-ox*q+oz*c,b=box(X,Z,.42,.42);if(!free_(b))continue;put('chair',X,Z,a0+(s>0?PI:0)+QR(-.35,.35),0,{hp:35,hh:.9});used.push(b)}};
 for(const q of hi)if(kind!='loft'&&kind!='hall'&&Q_()<.72){const w=wins.find(p=>p.lx==q.x&&p.lz==q.z),hh=w.y1-w.y0;for(const s of[-1,1]){const x=q.ax?q.s*(W-.05):q.x+s*.60,z=q.ax?q.z+s*.60:q.s*(D-.05),a=q.ax?(q.s<0?PI/2:-PI/2):(q.s<0?0:PI),fl_=(q.ax?q.s*s:-q.s*s)>0?1:-1;bx('curt',x,k*h.h+(w.y0+w.y1)/2-.02,z,.72,hh+.12,.06,{f,a:a+(fl_<0?PI:0),ghost:true,c:qp(['#ffffff','#f3e6d4','#e8eef0'])})}}
 const gable=r.q<0?0:1,ch=(o.chim||[1]).includes(r.q);
 if(ch&&!r.hall&&k<h.fl-(o.attic?1:0)){if(k==0){wall_('hearth',{sides:[gable],mid:1,m:'stone',low:1,hh:2.6})}else{const z=r.q*(D-.17);bx('lime',0,k*h.h+h.h/2-.04,z,1.2,h.h-.1,.34,{f,c:LIME[(h.hi*3+k*5)%6]});used.push(box(0,z,1.3,.5))}}
 if(kind=='kitchen'){const m=mid('table',Q_()<.5?0:PI/2);if(m){const a=m[3][1]-m[3][0]>m[3][3]-m[3][2]?0:PI/2,b=put('table',m[1],m[2],a,0,{hp:100});used.push(a?box(m[1],m[2],.8,1.8):box(m[1],m[2],1.8,.8));if(Q_()<.85)put('tset',m[1],m[2],a,.76,{on:b});if(Q_()<.45){const c=cos(a),s=sin(a);for(const q of[-1,1]){const X=m[1]+q*.58*s,Z=m[2]+q*.58*c,bb=a?box(X,Z,.28,1.6):box(X,Z,1.6,.28);if(free_(bb)){put('bench',X,Z,a,0,{hp:60});used.push(bb)}}}else chairs(m[1],m[2],1.8,.8,4,a)}
  wall_('buffet');wall_('sink');wall_('stove',{sides:[gable,2,3],m:'metal',hh:.8,low:0});if(Q_()<.6)wall_('clock');for(let i=0;i<2;i++)wall_('chair',{hp:35});if(Q_()<.6)wall_('sack',{hp:40});lamp_();deco('cross',1.95);deco('frame',1.35)}
 else if(kind=='parlour'){put('rug',0,(r.z0+r.z1)/2,PI/2,.0,{ghost:1});const m=mid('gtable',0);if(m){const b=put('gtable',m[1],m[2],0,0,{hp:45});used.push(m[3]);chairs(m[1],m[2],.6,.6,2,Q_()*.6)}wall_('clock');wall_('armoire');wall_('buffet');for(let i=0;i<3;i++)wall_('chair',{hp:35});lamp_();deco('frame',1.3,3);deco('cross',1.9)}
 else if(kind=='cafe'){const b=wall_('bar',{sides:[gable,2,3],hh:1.02,low:1});if(b)put('shelf',b.x-sin(b.a)*.30,b.z-cos(b.a)*.30,b.a,1.15,{ghost:1});for(let i=0;i<4;i++){const m=mid('gtable',0,60);if(m){put('gtable',m[1],m[2],0,0,{hp:45});used.push(box(m[1],m[2],.7,.7));chairs(m[1],m[2],.6,.6,2,Q_()*3)}}lamp_();deco('frame',1.4,2)}
 else if(kind=='bed'){const sd=[0,1,2,3];const bd=[];for(let i=0;i<(r.z1-r.z0>3.6?2:1);i++){/* head to the wall */let L=[];for(const s of sd){const along=s<2?2*W:r.z1-r.z0;for(let c=-along/2+.62;c<=along/2-.62;c+=.15){let x,z,a;if(s<2){x=c;z=s?r.z1-1.05:r.z0+1.05;a=s?PI:0}else{z=(r.z0+r.z1)/2+c;x=s==2?-W+1.05:W-1.05;a=s==2?PI/2:-PI/2}const b=s<2?box(x,z,1.12,2.04):box(x,z,2.04,1.12);if(free_(b))L.push([Q_(),x,z,a,b])}}if(L.length){L.sort((a,b)=>a[0]-b[0]);const[,x,z,a,b]=L[0];put('bed',x,z,a,0,{hp:110,hh:.72,hw:1,c:qp(['#ffffff','#d8e2ff','#e6ffe0'])});used.push(b);bd.push([x,z,a])}}
  wall_('armoire');wall_('wash');for(let i=0;i<2;i++)wall_('chair',{hp:35});if(Q_()<.5)lamp_();deco('cross',1.75);deco('frame',1.3,2)}
 else if(kind=='loft'){for(let i=0;i<5;i++)wall_('sack',{hp:40});if(Q_()<.5)wall_('table',{hp:80});if(Q_()<.5)wall_('bench',{hp:50});wall_('chair',{hp:35})}
 else if(kind=='hall'){if(Q_()<.6)wall_('bench',{hp:60});deco('cross',1.95)}else{if(Q_()<.4)wall_('chair',{hp:35});deco('frame',1.35)}}
function barn(h){const{f,w,d}=h,W=w/2-.5,D=d/2-.5;for(let i=0;i<7;i++){const s=i%2?1:-1,x=s*(W-.3),z=QR(-D,D);if(abs(z)<1.3)continue;bx('sack',x,.07+.37,z,.52,.74,.40,{f,a:QR(0,6),ghost:true});const i_=LIST.sack.length-1,X=f.x+x*cos(f.a)+z*sin(f.a),Z=f.z-x*sin(f.a)+z*cos(f.a);reg({x:X,y:f.y+.44,z:Z,hx:.24,hy:.37,hz:.2,c:1,s:0,m:'bag',i:-1,ln:[['sack',i_]]})}}
/* o.fl floors, eave height from the survey, o.bl blind sides (a and b are the ends of the ridge, c and e the long sides) */
function house(x,z,w,d,a,eave,o={}){const g=[[0,0],[1,1],[1,-1],[-1,1],[-1,-1]].map(([i,j])=>H(x+(i*w/2)*cos(a)+(j*d/2)*sin(a),z-(i*w/2)*sin(a)+(j*d/2)*cos(a)));const f={x,z,a,y:(o.base??(Math.max(...g)*.6+g.reduce((p,q)=>p+q,0)/5*.4))+.06},t=.46,fl=o.fl||max(1,Math.round(eave/2.8)),h=eave/fl,bl=o.bl||'',ruin=o.ruin||0,mat=o.mat||'stone',col=o.col||'#ffffff';const hi=HOUSES.length,HS={f,w,d,fl,h,o,hi};HOUSES.push(HS);planRooms(HS);
 bx(HS.rooms?'flag':'wood',0,-.02,0,w-.2,.18,d-.2,{f});bx('stone',0,-1.25,0,w+.05,2.4,d+.05,{f,ghost:true});
 const win=(n,len,k)=>Array.from({length:n},(_,i)=>({c:(i+.5)/n*len-len/2,w:.98,y0:k&&k==fl-1&&o.attic?.55:.92,y1:min(h-.42,k&&k==fl-1&&o.attic?1.45:2.42)}));
 for(let k=0;k<fl;k++){const rk=ruin&&k==fl-1?ruin:0,y=k*h,base={c:col,shut:o.shut||'#747768',ruin:rk,trim:o.trim,dress:o.dress,dcol:o.dcol,hi,k,lin:HS.rooms||fl==1?LIME[(hi*3+k*5)%LIME.length]:null};const nx=max(1,Math.round(w/3.3)),nz=max(1,Math.round(d/(o.bay||3.1)));
  const face=(ax,px,pz,len,n,out,key)=>{let ops=bl.includes(key)?[]:win(n,len,k);if(k==0&&(o.doors||'').includes(key)){if(!ops.length)ops=[{c:0}];const i=floor(ops.length/2);ops[i]={c:ops[i].c,w:1.12,y0:0,y1:min(h-.35,2.28)}}if(o.nest&&o.nest[0]==k&&o.nest[1]==key)for(const p of ops)p.open=1;wall(f,mat,ax,px,pz,len,y,h,t,ops,{...base,out})};
  face(1,-w/2+t/2,0,d,nz,-1,'c');face(1,w/2-t/2,0,d,nz,1,'e');face(0,0,-d/2+t/2,w-2*t,nx,-1,'a');face(0,0,d/2-t/2,w-2*t,nx,1,'b');
  if(k<fl-1){const part=ruin?.55:1,S=HS.st;/* boards and joists, open where the stairs come through */const slab=(x0,x1,z0,z1)=>{if(x1-x0>.02&&z1-z0>.02)bx('wood',(x0+x1)/2,y+h-.08,(z0+z1)/2,x1-x0,.16,z1-z0,{f})},X=(w-.9)/2,Z=(d-.9)/2;if(S){slab(-X,X,-Z,S.z0);slab(-X,X,S.z1,Z);slab(-X,S.x1,S.z0,S.z1);slab(S.x0,X,S.z0,S.z1)}else bx('wood',ruin?-w*.2:0,y+h-.08,0,(w-.9)*part,.16,d-.9,{f});
   for(let i=0;i<max(3,floor(d/1.5));i++){const z_=-d/2+.8+i*(d-1.6)/(max(3,floor(d/1.5))-1);if(S&&z_>S.z0-.08&&z_<S.z1+.08){const a=S.x1+(w-.8)/2;if(a>.2)bx('wood',S.x1-a/2,y+h-.24,z_,a,.17,.14,{f,ghost:true,c:'#8d7a60'})}else bx('wood',0,y+h-.24,z_,w-.8,.17,.14,{f,ghost:true,c:'#8d7a60'})}
   for(const s of[-1,1])if(o.band&&!bl.includes(s<0?'c':'e'))for(let q=0,n=Math.round(d);q<n;q++)bx('sill',s*(w/2+.03),y+h,-d/2+(q+.5)*d/n,d/n*1.08,.14,.16,{f,a:PI/2,ghost:true,c:o.dress||'#d9cdb2'})}
  if(!rk)for(const i of[-1,1])for(const j of[-1,1])for(let q=0,n=Math.round(h/.42);q<n;q++)bx('quoin',i*(w/2-(q%2?.13:.20)),y+(q+.5)*h/n,j*(d/2-(q%2?.20:.13)),q%2?.30:.46,h/n-.012,q%2?.46:.30,{f,ghost:true,c:o.dress||'#d9cdb2'})}
 const rh=o.rh||w*.46;if(!ruin){roofs.push({f,w,d,y:eave,h:rh,mat});for(const s of[-1,1]){for(let q=0,n=Math.round(d);q<n;q++)bx('sill',s*(w/2+.04),eave-.07,-d/2+(q+.5)*d/n,d/n*1.08,.16,.24,{f,a:PI/2,ghost:true,c:o.dress||'#d9cdb2'});for(let q=0,n=Math.round(d+.4);q<n;q++)bx('gut',s*(w/2+.42),eave-.02,-(d+.4)/2+(q+.5)*(d+.4)/n,(d+.4)/n*1.01,.13,.14,{f,a:s*PI/2,ghost:true});if(!bl.includes(s<0?'c':'e'))for(let y=.5;y<eave;y+=1)bx('pipe',s*(w/2+.07),min(y,eave-.55),d/2-.16,.09,1,.09,{f,a:s*PI/2,ghost:true})}
  for(const e of o.chim||[1])bx('chim',0,eave+rh-.05,e*(d/2-.55),.62,1.9,.92,{f,ghost:true})}
 else{for(let i=0;i<26*ruin+10;i++){const p=RR(-w/2-.6,w/2+.6),b=RR(-d/2-.6,d/2+.6),c=cos(f.a),s=sin(f.a);rock.push([x+p*c+b*s,z-p*s+b*c,RR(.12,.42)])}for(let i=0;i<6;i++)beams.push({x:x+RR(-w*.3,w*.3),z:z+RR(-d*.3,d*.3),y:RR(.5,1.5),r:R()*7,rx:RR(-.5,.5),l:RR(2.5,4.5)});heap(x+RR(-1,1),z+RR(-1.5,1.5),1.5)}furnish(HS);return f}
function heap(x,z,r){const g=H(x,z);for(let i=0;i<34*r;i++){const a=R()*7,q=sqrt(R())*r*1.25;rock.push([x+cos(a)*q,z+sin(a)*q,RR(.12,.40),max(0,(1-q/r/1.25))*r*.42])}reg({x,y:g+r*.12,z,hx:r*.62,hy:r*.32,hz:r*.62,c:1,s:0,m:'stone',nonav:r<1.2})}
function bags(x,z,len,a,rows=4){const g=H(x,z),n=floor(len/.56),c=cos(a),s=sin(a),i0=bagsL.length;for(let k=0;k<rows;k++)for(let i=0;i<n-(k%2);i++){const q=(i-(n-1-(k%2))/2)*.56;bagsL.push({x:x+q*c+RR(-.03,.03),y:g+.1+k*.19,z:z-q*s+RR(-.03,.03),r:a+RR(-.09,.09),s:RR(.94,1.05),c:_c.setHSL(.11,.10,RR(.72,1)).getHex()})}reg({x,y:g+rows*.1,z,hx:len/2,hy:rows*.1+.02,hz:.24,c,s,m:'bag',bags:Array.from({length:bagsL.length-i0},(_,i)=>i0+i)})}
const crates=[];
function crate(x,z,s=.8,a=0,y=0){const g=H(x,z)+y+s/2;crates.push(bx('wood',x,g,z,s*.93,s*.93,s*.93,{a,hp:55,c:'#7a6a50'}));bx('crate',x,g,z,s,s,s,{a,ghost:true,c:'#c9b48c'});crates[crates.length-1].tr=[LIST.crate.length-1]}
function wallLine(pts,h=1.1,m='stone2',th=.46){for(let i=1;i<pts.length;i++){const[ax,az]=pts[i-1],[bx_,bz]=pts[i],L=hypot(bx_-ax,bz-az),n=max(1,Math.round(L/2)),a=Math.atan2(-(bz-az),bx_-ax);for(let k=0;k<n;k++){const t=(k+.5)/n,x=lerp(ax,bx_,t),z=lerp(az,bz,t);if(road(x,z).d<.5||inHouse(x,z,.35))continue;const g=H(x,z);bx(m,x,g+h/2-.3,z,L/n+.03,h+.6,th,{a,hp:130});for(const q of[-.25,.25])bx('ash',x+cos(a)*q*L/n,g+h+.06,z-sin(a)*q*L/n,L/n*.5-.01,.16,th+.10,{a,ghost:true,c:'#cfc4aa',rz:RR(-.01,.01)})}}}
/* ---------- the houses, each at its surveyed place, angle and eave height ---------- */
const DR='#ded3ba',LM='#efe4cc';
/* facing straight down the Route d'Auvers: the upstairs window that held up Easy Company */
const inHouse=(x,z,m=0)=>HOUSES.some(h=>{const a=x-h.f.x,b=z-h.f.z;return abs(a*cos(h.f.a)-b*sin(h.f.a))<h.w/2+m&&abs(a*sin(h.f.a)+b*cos(h.f.a))<h.d/2+m});
const HMG=house(13.2,-.9,8.2,12.1,Math.atan2(5.1,-11),5.4,{fl:2,doors:'ce',bl:'b',shut:'#6d7060',dress:DR,chim:[-1,1],band:1});
house(17.3,-9.7,7.4,12.4,Math.atan2(10.6,6.7),8.1,{fl:3,attic:1,doors:'ae',bl:'c',mat:'plaster',col:LM,shut:'#8d8f8a',dress:DR,chim:[1],cafe:1});
house(24.6,-25.6,7.8,12.8,Math.atan2(6.3,-11.2),8.1,{mat:'stone2',fl:3,attic:1,doors:'ce',bl:'b',shut:'#6d5146',dress:DR,chim:[-1,1],band:1});
house(29.9,-33.2,8.6,5.4,Math.atan2(3.7,-6.5),8.1,{fl:3,attic:1,doors:'ce',bl:'ab',mat:'plaster',col:'#e6d6bb',shut:'#6f7463',dress:DR,chim:[1]});
house(11.8,-40.1,7.9,11.6,Math.atan2(5.8,-10.1),8.8,{fl:3,attic:1,doors:'ce',bl:'b',shut:'#77706a',dress:DR,chim:[-1,1],band:1});
house(16.8,-48.8,7.9,8.7,Math.atan2(4.4,-7.6),8.9,{fl:3,attic:1,doors:'ce',bl:'a',mat:'plaster',col:'#d9c8ad',shut:'#7c8078',dress:DR,ruin:.55});
house(37.3,-39.7,6.8,11.2,Math.atan2(12.2,-6.5),4.9,{fl:2,doors:'ce',bl:'ab',mat:'brick',shut:'#6c6f58',dress:DR,chim:[1]});
house(51.7,-76.5,6.1,5,Math.atan2(2.2,-4.8),6.5,{fl:2,doors:'e',bl:'b',shut:'#6f5a48',dress:DR,chim:[1]});
house(56.3,-86.4,6,16.8,Math.atan2(7.1,-15),6.6,{fl:2,doors:'ce',bl:'a',mat:'plaster',col:LM,shut:'#83867a',dress:DR,chim:[-1,1]});
house(38,-110.6,6.5,11.1,1.0855,3.6,{fl:1,doors:'e',bl:'b',dress:DR,shut:'#6d7060',chim:[],mat:'brick',rh:2.2});
house(.6,-82.9,7.6,14,-.8337,7.3,{mat:'stone2',fl:3,attic:1,doors:'ce',shut:'#7a4f42',dress:DR,chim:[-1,1],band:1});
/* the old row standing in the fork between the two roads */
house(-14.6,10.4,5.2,6.6,Math.atan2(-3.8,7.2),4.4,{fl:1,doors:'e',bl:'b',dress:DR,shut:'#8d8f8a',chim:[-1],rh:3});
house(-17.9,16.8,5.6,8.1,Math.atan2(-3.8,7.2),6.2,{fl:2,doors:'ce',bl:'ab',mat:'plaster',col:'#e3d5bb',dress:DR,shut:'#6d7060',chim:[1]});
house(-21.4,23.4,5.6,6.6,Math.atan2(-3.8,7.2),6.2,{fl:2,doors:'e',bl:'a',dress:DR,shut:'#7a4f42',ruin:.6});
house(-61.3,96,5,28,Math.atan2(-14.1,25.6),4.2,{fl:1,doors:'ce',dress:DR,shut:'#747768',chim:[-1,1]});
house(46.3,-106,7.6,7,Math.atan2(3.2,-6.1),9.7,{fl:3,doors:'e',mat:'brick',dress:DR,shut:'#8d8f8a',chim:[1]});
house(73,-116.4,7,27,Math.atan2(12.6,-25),8.3,{fl:3,attic:1,doors:'c',dress:DR,shut:'#6f7463',chim:[-1,0,1]});
/* sheds and a barn */
house(-51.6,33,5,8.4,Math.atan2(-4.4,-7.4),3,{fl:1,doors:'ce',bl:'ab',dress:DR,chim:[],rh:2.4});house(-38,23,7,10.4,Math.atan2(-.975,.217),5.6,{fl:2,doors:'ce',mat:'plaster',col:'#e6d6bb',dress:DR,shut:'#7c8078',chim:[1]});
/* a shell south of the café: standing in the air photograph of the 1950s with its walls and no roof, gone today */
house(7.6,14.6,7.6,12,Math.atan2(5.1,-11),5.4,{fl:2,doors:'ce',dress:DR,shut:'#6d7060',ruin:.8});
/* the rest of the row and the yards behind it, from the IGN survey, kept only where the air photograph of the 1950s shows a roof */
house(12.1,-93.3,7.4,17.3,-.8337,7.9,{fl:3,attic:1,doors:'ce',bl:'b',dress:DR,shut:'#7a4f42',chim:[-1,1],mat:'plaster',col:'#d9c8ad'});
house(18,-56,4.9,13,1.0755,6,{fl:2,doors:'e',bl:'c',dress:DR,shut:'#6d5146',chim:[-1,1]});
house(21.6,-15.4,6.4,12.9,-2.1684,7,{fl:2,doors:'b',bl:'e',dress:DR,shut:'#6d7060',chim:[1],ruin:.5});
house(-24.1,28.7,5.6,5.2,-.4789,6.1,{fl:2,doors:'ce',bl:'ab',dress:DR,shut:'#7c8078',chim:[1],mat:'plaster',col:LM});
house(-26.6,33.7,5.6,5.8,2.6785,4.2,{fl:1,doors:'c',bl:'b',dress:DR,shut:'#7a4f42',chim:[1],rh:2.4});
house(-3.9,34.2,4.7,7.2,1.0418,2.9,{fl:1,doors:'c',dress:DR,shut:'#83867a',chim:[],rh:1.8});
house(37.4,-29.4,2.5,6.6,2.6043,2.6,{fl:1,doors:'e',dress:DR,shut:'#6d5146',chim:[],rh:1.3});
house(69.5,-73.4,4.5,14.2,2.4397,7.3,{fl:2,doors:'ce',bl:'b',dress:DR,shut:'#7c8078',chim:[],mat:'brick',rh:1.7});
house(73.1,-82.5,4.5,11.5,-2.1404,7.5,{fl:2,doors:'c',dress:DR,shut:'#6f7463',chim:[],mat:'brick',rh:1.7});
house(32.8,-104,3.5,9.6,-.6488,2.8,{fl:1,doors:'e',bl:'a',dress:DR,shut:'#77706a',chim:[],mat:'brick',rh:1.4});
/* garden walls along the old plot lines */
wallLine([[-9,-9.5],[-4.5,-14.5],[1.5,-22],[5.4,-29]],1.75);wallLine([[-9,-9.5],[-24,-13],[-41,-17]],1.15);wallLine([[-41,-17],[-46,-3.5]],1.1);wallLine([[8.2,-30.5],[-6,-22]],1.3);wallLine([[21,6],[27,17],[14,24]],1.3);wallLine([[-6.5,14],[2,25],[-6,41]],1.2);wallLine([[-27,33],[-36,50]],1.15);
wallLine([[8,-51],[-4,-44]],1.2);wallLine([[39.5,-46],[47,-58],[47.5,-69]],1.6);wallLine([[27,-73],[33,-81],[41,-93]],1.35);wallLine([[-74,8],[-60,-9],[-41,-17]],1.05);wallLine([[-38,58],[-24,66],[-10,62]],1.1);wallLine([[29,-20],[40,-26],[46,-34]],1.3);
/* German road block and firing positions */
bags(4.6,-10.6,2.8,.9);bags(-2.4,-5.5,3.0,-.35);bags(6.3,3.6,2.4,-1.15);bags(24.5,-46.8,3.2,.55);bags(31.5,-51.8,2.6,.52);bags(37.8,-70,2.8,.55);bags(48.6,-88.2,3.2,.46,5);bags(53.6,-90.2,2.4,1.3,5);bags(-33,1.6,2.6,1.35,3);bags(-52,18,2.4,1.35,3);bags(-2.5,9.4,3,.9);
crate(8,-16.2,.9,.3);crate(8.9,-17,.7,.9);crate(20.4,-31.3,.9,.2);crate(19.6,-55.4,.9,.5);crate(20.5,-55.1,.8,.1);crate(20,-55.3,.7,.7,.85);crate(42.6,-68,.9,.4);crate(-12,-7.2,.9,.4);crate(27.6,-62.6,.8,.8);crate(46.2,-93.5,.8,.4);
for(const[x,z,r]of[[14.5,-54.5,1.7],[10.2,-46.5,1.4],[-24.5,28.5,1.6],[-17.4,26.8,1.3],[23.8,-52.6,1.5],[3.5,-15.5,1.1],[-8,4.8,1.2],[40,-83.5,1.4]])heap(x,z,r);
/* kerbs up the Rue de l'Octroi */
for(const q of RS)if(q[6]==2){const L=hypot(q[2]-q[0],q[3]-q[1]),n=Math.round(L),a=Math.atan2(-(q[3]-q[1]),q[2]-q[0]);for(let i=0;i<n;i++)for(const s of[-1,1]){const t=(i+.5)/n,x=lerp(q[0],q[2],t)+sin(a)*s*(q[7]+.12),z=lerp(q[1],q[3],t)+cos(a)*s*(q[7]+.12);if(hypot(x,z)<9||z<-122||RS.some(e=>e!==q&&e[6]!=2&&road(x,z).d<-.2)||road(x,z).d<-.15)continue;bx('kerb',x,H(x,z)-.03,z,L/n-.012,.22,.15,{a,ghost:true,c:'#8f8b82',rz:RR(-.012,.012)})}}
