// orthographic z-buffer: nv verts (u,v in pixels, depth, K attributes), nt triangles with an id
#include <math.h>
void rast(int nv,const float*P,int K,const float*A,int nt,const int*T,const int*ID,int W,int H,float*Z,float*O,int*I){
 for(int t=0;t<nt;t++){const float*a=P+3*T[3*t],*b=P+3*T[3*t+1],*c=P+3*T[3*t+2];float ar=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(ar)<1e-9f)continue;
  int x0=floorf(fminf(a[0],fminf(b[0],c[0]))),x1=ceilf(fmaxf(a[0],fmaxf(b[0],c[0]))),y0=floorf(fminf(a[1],fminf(b[1],c[1]))),y1=ceilf(fmaxf(a[1],fmaxf(b[1],c[1])));if(x0<0)x0=0;if(y0<0)y0=0;if(x1>=W)x1=W-1;if(y1>=H)y1=H-1;
  for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float w1=((x-a[0])*(c[1]-a[1])-(y-a[1])*(c[0]-a[0]))/ar,w2=((b[0]-a[0])*(y-a[1])-(b[1]-a[1])*(x-a[0]))/ar,w0=1-w1-w2;if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue;
   float z=w0*a[2]+w1*b[2]+w2*c[2];int p=y*W+x;if(z<=Z[p])continue;Z[p]=z;I[p]=ID?ID[t]:0;for(int k=0;k<K;k++)O[p*K+k]=w0*A[T[3*t]*K+k]+w1*A[T[3*t+1]*K+k]+w2*A[T[3*t+2]*K+k];}}}
