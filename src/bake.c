// sky visibility for every half metre of the town: cosine-ready first-order directions, traced against boxes, roofs, trees and ground
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#include <pthread.h>
typedef struct{float x,y,z,hx,hy,hz,c,s;}Bx;typedef struct{float x,y,z,c,s,w,d,h;}Rf;typedef struct{float x,y,z,r,o;}Tr;
Bx*B;Rf*Rr;Tr*Tt;float*HG;int nb,nr,nt,HW,HD;float HX,HZ,HS;
#define C 4.f
#define GN 120
int*cell[GN][GN];int cn[GN][GN];int*rc[GN][GN];int rn[GN][GN];int*tc[GN][GN];int tn[GN][GN];float gx0,gz0;
int NX,NY,NZ;float S,K;unsigned char*O;unsigned char*V;
static float H(float x,float z){float u=(x-HX)/HS,v=(z-HZ)/HS;if(u<0)u=0;if(v<0)v=0;if(u>HW-2)u=HW-2;if(v>HD-2)v=HD-2;int i=u,j=v;float a=u-i,b=v-j;float*p=HG+j*HW+i;return(p[0]*(1-a)+p[1]*a)*(1-b)+(p[HW]*(1-a)+p[HW+1]*a)*b;}
static int inbox(Bx*b,float x,float y,float z){float px=x-b->x,pz=z-b->z;return fabsf(y-b->y)<b->hy&&fabsf(px*b->c-pz*b->s)<b->hx&&fabsf(px*b->s+pz*b->c)<b->hz;}
static int hitb(Bx*b,const float*o,const float*d,float mx){float px=o[0]-b->x,py=o[1]-b->y,pz=o[2]-b->z,p[3]={px*b->c-pz*b->s,py,px*b->s+pz*b->c},e[3]={d[0]*b->c-d[2]*b->s,d[1],d[0]*b->s+d[2]*b->c},h[3]={b->hx,b->hy,b->hz},lo=0.02f,hi=mx;
 for(int k=0;k<3;k++){if(fabsf(e[k])<1e-7f){if(fabsf(p[k])>h[k])return 0;continue;}float a=(-h[k]-p[k])/e[k],c=(h[k]-p[k])/e[k];if(a>c){float t=a;a=c;c=t;}if(a>lo)lo=a;if(c<hi)hi=c;if(lo>hi)return 0;}return 1;}
static int hitr(Rf*r,const float*o,const float*d){float px=o[0]-r->x,pz=o[2]-r->z,lx=px*r->c-pz*r->s,ly=o[1]-r->y,lz=px*r->s+pz*r->c,ex=d[0]*r->c-d[2]*r->s,ey=d[1],ez=d[0]*r->s+d[2]*r->c,W=r->w/2+.35f,D=r->d/2+.35f;
 for(int s=-1;s<2;s+=2){/* slope: y = h*(1-s*x/W) for s*x in 0..W */float den=ey+r->h*s*ex/W,num=r->h*(1-s*lx/W)-ly;if(fabsf(den)<1e-6f)continue;float t=num/den;if(t<.02f)continue;float x=(lx+ex*t)*s,z=lz+ez*t;if(x>=0&&x<=W&&fabsf(z)<=D)return 1;}return 0;}
static float trace(const float*o,const float*d,unsigned*rng,int*mark,int id,int*markr,int*markt){/* 1 = reaches sky */
 float x=o[0],z=o[2];int i=floorf((x-gx0)/C),j=floorf((z-gz0)/C),si=d[0]>0?1:-1,sj=d[2]>0?1:-1;float ix=fabsf(d[0])>1e-6?C/fabsf(d[0]):1e9,iz=fabsf(d[2])>1e-6?C/fabsf(d[2]):1e9;float ti=fabsf(d[0])>1e-6?((gx0+(i+(si>0))*C)-x)/d[0]:1e9,tj=fabsf(d[2])>1e-6?((gz0+(j+(sj>0))*C)-z)/d[2]:1e9,t0=0,T=1;
 while(t0<70){if(i<0||j<0||i>=GN||j>=GN)break;for(int q=0;q<cn[i][j];q++){int b=cell[i][j][q];if(mark[b]==id)continue;mark[b]=id;if(hitb(B+b,o,d,1e9))return 0;}for(int q=0;q<rn[i][j];q++){int b=rc[i][j][q];if(markr[b]==id)continue;markr[b]=id;if(hitr(Rr+b,o,d))return 0;}
  for(int q=0;q<tn[i][j];q++){int b=tc[i][j][q];if(markt[b]==id)continue;markt[b]=id;Tr*r=Tt+b;float a[3]={o[0]-r->x,(o[1]-r->y)*1.15f,o[2]-r->z},e[3]={d[0],d[1]*1.15f,d[2]};float A=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],bb=a[0]*e[0]+a[1]*e[1]+a[2]*e[2],c=a[0]*a[0]+a[1]*a[1]+a[2]*a[2]-r->r*r->r,D=bb*bb-A*c;if(D<=0)continue;float sq=sqrtf(D),u=(-bb-sq)/A,v=(-bb+sq)/A;if(v<=0)continue;if(u<0)u=0;T*=expf(-(v-u)*r->o);}
  if(ti<tj){t0=ti;ti+=ix;i+=si;}else{t0=tj;tj+=iz;j+=sj;}if(o[1]+d[1]*t0>26)break;}
 for(float t=.6f;t<45;t*=1.35f){if(o[1]+d[1]*t<H(o[0]+d[0]*t,o[2]+d[2]*t))return 0;}return T;}
#define NR 64
float RD[8][NR][3];
static void*run(void*a){int w=(int)(long)a;int*mk=calloc(nb,4),*mr=calloc(nr+1,4),*mt=calloc(nt+1,4);int id=0;unsigned rg=7;for(int z=w;z<NZ;z+=2)for(int x=0;x<NX;x++){float px=HX+(x+.5f)*S,pz=HZ+(z+.5f)*S,g=H(px,pz);for(int y=0;y<NY;y++){float q=y/K,py=g+q*q+(y?0:.06f);float o[3]={px,py,pz};long n=((long)z*NY+y)*NX+x;int i=floorf((px-gx0)/C),j=floorf((pz-gz0)/C),bad=0;if(i>=0&&j>=0&&i<GN&&j<GN)for(int q=0;q<cn[i][j]&&!bad;q++)bad=inbox(B+cell[i][j][q],px,py,pz);if(bad){V[n]=0;continue;}V[n]=1;
  float s=0,v[3]={0,0,0};float(*R)[3]=RD[(x*5+z*3+y)&7];for(int k=0;k<NR;k++){if(R[k][1]<.01f)continue;float t=trace(o,R[k],&rg,mk,++id,mr,mt);s+=t;for(int c=0;c<3;c++)v[c]+=t*R[k][c];}s/=NR;for(int c=0;c<3;c++)v[c]*=2.f/NR;O[n*4]=fminf(255,s*255+.5f);for(int c=0;c<3;c++)O[n*4+1+c]=fmaxf(0,fminf(255,(v[c]*.5f+.5f)*255+.5f));}if(!w&&z%40==0){fprintf(stderr,"%d ",z*100/NZ);}}return 0;}
int main(int c,char**v){FILE*f=fopen(v[1],"rb");int h[5];float p[8];fread(h,4,5,f);fread(p,4,3,f);nb=h[0];nr=h[1];nt=h[2];HW=h[3];HD=h[4];HX=p[0];HZ=p[1];HS=p[2];B=malloc(nb*32);Rr=malloc(nr*32);Tt=malloc(nt*20);HG=malloc(HW*HD*4);fread(B,32,nb,f);fread(Rr,32,nr,f);fread(Tt,20,nt,f);fread(HG,4,HW*HD,f);
 S=.5f;NX=HW*HS/S;NZ=HD*HS/S;NY=10;K=9.f/sqrtf(17);O=calloc((long)NX*NY*NZ,4);V=calloc((long)NX*NY*NZ,1);gx0=HX-20;gz0=HZ-20;
#define PUT(arr,cnt,X,Z,R,id) for(int i=floorf((X-R-gx0)/C);i<=floorf((X+R-gx0)/C);i++)for(int j=floorf((Z-R-gz0)/C);j<=floorf((Z+R-gz0)/C);j++)if(i>=0&&j>=0&&i<GN&&j<GN){arr[i][j]=realloc(arr[i][j],(cnt[i][j]+1)*4);arr[i][j][cnt[i][j]++]=id;}
 for(int b=0;b<nb;b++){float R=hypotf(B[b].hx,B[b].hz);PUT(cell,cn,B[b].x,B[b].z,R,b)}for(int b=0;b<nr;b++){float R=hypotf(Rr[b].w/2+.4f,Rr[b].d/2+.4f);PUT(rc,rn,Rr[b].x,Rr[b].z,R,b)}for(int b=0;b<nt;b++){float R=Tt[b].r;PUT(tc,tn,Tt[b].x,Tt[b].z,R,b)}
 for(int q=0;q<8;q++)for(int k=0;k<NR;k++){float y=1-2*(k+.5f)/NR,r=sqrtf(1-y*y),a=k*2.399963f+q*.785f*.37f+q;RD[q][k][0]=r*cosf(a);RD[q][k][1]=y;RD[q][k][2]=r*sinf(a);}
 pthread_t t[2];for(long i=0;i<2;i++)pthread_create(t+i,0,run,(void*)i);for(int i=0;i<2;i++)pthread_join(t[i],0);
 // fill points inside walls from their lit neighbours, then one light smoothing pass
 for(int it=0;it<3;it++){unsigned char*W=malloc((long)NX*NY*NZ);memcpy(W,V,(long)NX*NY*NZ);for(int z=0;z<NZ;z++)for(int y=0;y<NY;y++)for(int x=0;x<NX;x++){long n=((long)z*NY+y)*NX+x;if(V[n])continue;int s[4]={0},k=0;for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int e=0;e<2;e++){int X=x+a,Z=z+b,Y=y+e;if(X<0||Z<0||X>=NX||Z>=NZ||Y>=NY)continue;long m=((long)Z*NY+Y)*NX+X;if(V[m]){k++;for(int q=0;q<4;q++)s[q]+=O[m*4+q];}}if(k){for(int q=0;q<4;q++)O[n*4+q]=s[q]/k;W[n]=1;}}memcpy(V,W,(long)NX*NY*NZ);free(W);}
 for(long n=0;n<(long)NX*NY*NZ;n++)if(!V[n]){O[n*4]=0;O[n*4+1]=O[n*4+2]=O[n*4+3]=128;}
 float hd[8]={NX,NY,NZ,HX,HZ,S,K,0};f=fopen(v[2],"wb");fwrite(hd,4,8,f);fwrite(O,4,(long)NX*NY*NZ,f);fclose(f);printf("%d %d %d\n",NX,NY,NZ);}
