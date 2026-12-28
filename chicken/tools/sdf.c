// 距離関数の評価。gcc -O3 -march=native -ffast-math -fopenmp -shared -fPIC
#include <math.h>
#include <string.h>
#define N 20
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float dseg(const float*p,const float*a,const float*b,float ra,float rb,float*t){
 float bx=b[0]-a[0],by=b[1]-a[1],bz=b[2]-a[2],x=p[0]-a[0],y=p[1]-a[1],z=p[2]-a[2];
 float h=cl((x*bx+y*by+z*bz)/(bx*bx+by*by+bz*bz+1e-9f),0,1);*t=h;x-=bx*h;y-=by*h;z-=bz*h;return sqrtf(x*x+y*y+z*z)-(ra+(rb-ra)*h);}
static inline float dot3(const float*a,const float*b){return a[0]*b[0]+a[1]*b[1]+a[2]*b[2];}
static float dtri(const float*p,const float*a,const float*b,const float*c){
 float ab[3],bc[3],ca[3],pa[3],pb[3],pc[3],n[3];for(int i=0;i<3;i++){ab[i]=b[i]-a[i];bc[i]=c[i]-b[i];ca[i]=a[i]-c[i];pa[i]=p[i]-a[i];pb[i]=p[i]-b[i];pc[i]=p[i]-c[i];}
 #define CR(o,u,v) o[0]=u[1]*v[2]-u[2]*v[1];o[1]=u[2]*v[0]-u[0]*v[2];o[2]=u[0]*v[1]-u[1]*v[0];
 CR(n,ab,ca) float t[3];CR(t,ab,n) float s1=dot3(t,pa);CR(t,bc,n) float s2=dot3(t,pb);CR(t,ca,n) float s3=dot3(t,pc);
 if((s1>0)+(s2>0)+(s3>0)==3||(s1<0)+(s2<0)+(s3<0)==3){float d=dot3(n,pa);return sqrtf(d*d/(dot3(n,n)+1e-12f));}
 float m=1e18f;const float*E[3]={ab,bc,ca},*Q[3]={pa,pb,pc};
 for(int e=0;e<3;e++){float h=cl(dot3(E[e],Q[e])/(dot3(E[e],E[e])+1e-12f),0,1),x=E[e][0]*h-Q[e][0],y=E[e][1]*h-Q[e][1],z=E[e][2]*h-Q[e][2],d=x*x+y*y+z*z;if(d<m)m=d;}return sqrtf(m);}
static inline float dell(const float*p,const float*q){ // a=center b=radii(x,up,long) c=long axis
 float w[3]={q[11],q[12],q[13]},l=1/sqrtf(dot3(w,w));w[0]*=l;w[1]*=l;w[2]*=l;
 int e=fabsf(w[0])>.9f;float u[3]={(e?0:1)-w[e]*w[0],(e?1:0)-w[e]*w[1],-w[e]*w[2]};l=1/sqrtf(dot3(u,u)+1e-9f);u[0]*=l;u[1]*=l;u[2]*=l;float v[3];CR(v,w,u)
 float d[3]={p[0]-q[3],p[1]-q[4],p[2]-q[5]},x=dot3(d,u),y=dot3(d,v),z=dot3(d,w),rx=q[6],ry=q[7],rz=q[8];
 float a=x/rx,b=y/ry,c=z/rz,k0=sqrtf(a*a+b*b+c*c);a/=rx;b/=ry;c/=rz;float k1=sqrtf(a*a+b*b+c*c);return k0<1e-4f?-fminf(rx,fminf(ry,rz)):k0*(k0-1)/(k1+1e-9f);}
// q: type op k a3 b3 ra rb c3
void prims(int np,const float*P,const float*o,float h,int nx,int ny,int nz,float*out){
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int l=0;l<nz;l++){
  float p[3]={o[0]+i*h,o[1]+j*h,o[2]+l*h},D=1e3f,t;
  for(int n=0;n<np;n++){const float*q=P+n*N;float d;int ty=(int)q[0];
   if(ty==0)d=dseg(p,q+3,q+6,q[9],q[10],&t);else if(ty==1)d=dell(p,q);else d=dtri(p,q+3,q+6,q+11)-q[9];
   float k=q[2];
   if(q[1]<.5f){if(k<=0)D=fminf(D,d);else{float g=fmaxf(k-fabsf(D-d),0)/k;D=fminf(D,d)-g*g*k*.25f;}}
   else{d=-d;if(k<=0)D=fmaxf(D,d);else{float g=fmaxf(k-fabsf(D-d),0)/k;D=fmaxf(D,d)+g*g*k*.25f;}}}
  out[((size_t)i*ny+j)*nz+l]=D;}}
// 筋束: S: id a3 ra b3 rb s0 s1   → 上位3つの(id,距離)と先頭の媒介変数
void strands(int ns,const float*S,const float*o,float h,int nx,int ny,int nz,const float*E,float emax,int*id,float*dd,float*par){
 #pragma omp parallel for schedule(dynamic)
 for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int l=0;l<nz;l++){size_t x=((size_t)i*ny+j)*nz+l;
  int I[3]={-1,-1,-1};float D[3]={99,99,99},T=0,t;
  if(E[x]<emax){float p[3]={o[0]+i*h,o[1]+j*h,o[2]+l*h};
   for(int n=0;n<ns;n++){const float*s=S+n*11;int m=(int)s[0];float d=dseg(p,s+1,s+5,s[4],s[8],&t);
    if(d>=D[2])continue;
    if(m==I[0]){if(d<D[0]){D[0]=d;T=s[9]+(s[10]-s[9])*t;}continue;}
    if(m==I[1]){if(d>=D[1])continue;D[1]=d;}else if(m==I[2]){D[2]=d;}else{D[2]=d;I[2]=m;}
    if(D[2]<D[1]&&m!=I[1]){float a=D[1];D[1]=D[2];D[2]=a;int b=I[1];I[1]=I[2];I[2]=b;}
    if(D[1]<D[0]){float a=D[0];D[0]=D[1];D[1]=a;int b=I[0];I[0]=I[1];I[1]=b;if(I[0]==m)T=s[9]+(s[10]-s[9])*t;}}}
  for(int k=0;k<3;k++){id[x*3+k]=I[k];dd[x*3+k]=D[k];}par[x]=T;}}
